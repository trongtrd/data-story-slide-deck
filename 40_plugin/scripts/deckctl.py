#!/usr/bin/env python3
"""
Data Story Slide Deck command-line entry point (`<plugin-root>/scripts/deckctl.py`).

One command for every skill step, runnable from any deck workspace on Windows, macOS, or Linux:

  deckctl.py doctor                                   check Python, packages, slide renderer (PowerPoint or LibreOffice), fonts, plugin files
  deckctl.py init     --workspace W                   create inputs/ artifacts/ renders/ output/
  deckctl.py validate --workspace W [--json]          G1–G4 contract + SWD checks (validate_spec.py)
  deckctl.py draft    --workspace W                   check and draw artifacts/g3_draft.yaml before the owner approves G3 (D-144)
  deckctl.py stamp    --artifact F --gate G1|G2|G3 --approved-by NAME   record a user approval (D-021)
  deckctl.py build    --workspace W [--live-reveal]   compile .pptx + .html, then QA renders from the .pptx
                                                      (a .pptx edited since the last build is kept as *.edited-<time>.pptx first)
  deckctl.py qa       --workspace W [--target F]      every deck of the last build, live-reveal deck included (D-118):
                                                      typography QA + QA renders (PowerPoint, else LibreOffice; D-044)
                                                      + HTML QA in a headless browser when output/presentation.html exists (D-048)
                                                      -> renders/qa_status.json: passed | failed | not_run per check and file
  deckctl.py smoke    [--keep DIR]                    validate + build the bundled quickstart example

Python packages live in a private virtual environment created by `install.py`
(`$DATA_STORY_SLIDE_DECK_HOME/venv`, else the `venv` beside an installed plugin copy, default `~/.data-story-slide-deck/venv`). When this script is started with an
interpreter that lacks them, it re-runs itself with that environment's Python.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPTS_DIR.parent
REQUIRED_MODULES = ("yaml", "pptx", "PIL", "jsonschema", "pypdfium2", "lxml")
MIN_PYTHON = (3, 10)
BUILD_MANIFEST = "build_manifest.json"


def data_story_slide_deck_home() -> Path:
    """`DATA_STORY_SLIDE_DECK_HOME`, else the installed home this plugin copy lives in (`<home>/plugin`, also after
    `install.py --home`), else `~/.data-story-slide-deck`."""
    if os.environ.get("DATA_STORY_SLIDE_DECK_HOME"):
        return Path(os.environ["DATA_STORY_SLIDE_DECK_HOME"])
    if PLUGIN_ROOT.name == "plugin" and (PLUGIN_ROOT.parent / "venv").is_dir():
        return PLUGIN_ROOT.parent
    return Path.home() / ".data-story-slide-deck"


def venv_python() -> Path:
    venv = data_story_slide_deck_home() / "venv"
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def missing_modules() -> List[str]:
    missing = []
    for name in REQUIRED_MODULES:
        try:
            importlib.import_module(name)
        except ImportError:
            missing.append(name)
    return missing


def ensure_runtime() -> None:
    """Re-run under the private venv when packages are missing; otherwise explain how to install them."""
    if not missing_modules():
        return
    vpy = venv_python()
    if vpy.exists() and Path(sys.executable).resolve() != vpy.resolve() and not os.environ.get("DATA_STORY_SLIDE_DECK_REEXEC"):
        env = dict(os.environ, DATA_STORY_SLIDE_DECK_REEXEC="1")
        sys.exit(subprocess.call([str(vpy), str(Path(__file__).resolve()), *sys.argv[1:]], env=env))
    print(
        "[ERROR] Missing Python packages: " + ", ".join(missing_modules()) + ".\n"
        f"        Run: python {PLUGIN_ROOT / 'install.py'} --deps-only   (creates {data_story_slide_deck_home() / 'venv'})",
        file=sys.stderr,
    )
    sys.exit(3)


# ==============================================================================
# doctor
# ==============================================================================


def registered_aptos() -> Optional[str]:
    """Windows: Aptos as registered in the system or user font list (file anywhere, e.g. installed by Office), or None."""
    try:
        import winreg
    except ImportError:
        return None
    for root, label in ((winreg.HKEY_LOCAL_MACHINE, "system font list"), (winreg.HKEY_CURRENT_USER, "user font list")):
        try:
            with winreg.OpenKey(root, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts") as key:
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                    except OSError:
                        break
                    if str(name).lower().startswith("aptos"):
                        return f"the {label} ({value})"
                    i += 1
        except OSError:
            continue
    return None


def aptos_font_lookup() -> Tuple[Optional[str], List[str]]:
    """D-080 §4: where Aptos is installed (the Windows font lists, system or user font folders, or Microsoft 365's
    cloud-font cache), or None; plus the folders that exist but could not be read (a sandboxed agent, run 5 §5.6)."""
    registered = registered_aptos()
    if registered:
        return registered, []
    home = Path.home()
    local = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
    places = [
        Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
        local / "Microsoft" / "Windows" / "Fonts",
        local / "Microsoft" / "FontCache" / "4" / "CloudFonts",
        Path("/Library/Fonts"), home / "Library" / "Fonts",
        home / "Library" / "Group Containers" / "UBF8T346G9.Office" / "FontCache" / "4" / "CloudFonts",
        Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), home / ".fonts", home / ".local" / "share" / "fonts",
    ]
    unread: List[str] = []
    for place in places:
        try:
            if not place.is_dir():
                continue
            for hit in place.rglob("*"):
                if hit.name.lower().startswith("aptos"):
                    return str(hit.parent if hit.is_file() else hit), []
        except OSError:
            unread.append(str(place))
    return None, unread


def aptos_font_found() -> Optional[str]:
    return aptos_font_lookup()[0]


def doctor() -> int:
    checks: List[Tuple[str, str, str]] = []  # (name, OK | WARN | FAIL, detail)
    checks.append(("Python >= 3.10", "OK" if sys.version_info >= MIN_PYTHON else "FAIL", sys.version.split()[0] + f" ({sys.executable})"))
    miss = missing_modules()
    checks.append(("Python packages", "FAIL" if miss else "OK", "all present" if not miss else "missing: " + ", ".join(miss)))
    # D-046 Z6: say which interpreter the pipeline will use; a system Python that has the packages hides a broken venv
    vpy = venv_python()
    in_venv = vpy.exists() and Path(sys.executable).resolve() == vpy.resolve()
    if in_venv:
        checks.append(("Pipeline interpreter", "OK", f"private environment {vpy}"))
    elif miss:
        checks.append(("Pipeline interpreter", "OK" if vpy.exists() else "FAIL", f"{vpy} (re-run happens automatically)" if vpy.exists() else f"no private environment at {vpy}"))
    elif vpy.exists():
        checks.append((
            "Pipeline interpreter", "WARN",
            f"{sys.executable} (it has the packages, so the private environment is not used or checked here; "
            f"check it with: {vpy} {Path(__file__).resolve()} doctor)",
        ))
    else:
        checks.append(("Pipeline interpreter", "OK", f"{sys.executable} (no private environment at {vpy})"))

    for rel in ("contracts/slide_spec.schema.yaml", "contracts/workflow.md", "knowledge/INDEX.md", "examples/quickstart/artifacts/slide_spec.yaml"):
        checks.append((f"plugin file {rel}", "OK" if (PLUGIN_ROOT / rel).exists() else "FAIL", str(PLUGIN_ROOT / rel)))
    n_cards = len(list((PLUGIN_ROOT / "knowledge").glob("*/*.md")))
    checks.append(("bundled knowledge cards", "OK" if n_cards >= 52 else "FAIL", f"{n_cards} cards"))

    # D-044: QA images of the real .pptx come from PowerPoint, else LibreOffice; without either the deck is still
    # built and the user checks the .pptx themself, so a missing renderer is a warning, not a failure.
    sys.path.insert(0, str(SCRIPTS_DIR))
    try:
        from render_qa_pngs import choose_renderers, soffice_version

        found = choose_renderers()
        if found:
            names = [("Microsoft PowerPoint" if n == "powerpoint" else f"{soffice_version(exe)} at {exe}") for n, exe in found]
            checks.append(("Slide renderer (G4 QA images)", "OK", "will use " + names[0] + (f"; fallback: {names[1]}" if len(names) > 1 else "")))
        else:
            checks.append((
                "Slide renderer (G4 QA images)", "WARN",
                "neither PowerPoint nor LibreOffice found: decks still build, but you check output/presentation.pptx yourself "
                "(install either one for automatic QA images)",
            ))
    except ImportError as exc:
        checks.append(("Slide renderer (G4 QA images)", "WARN", f"cannot check: {exc}"))
    try:
        from html_qa import find_browser

        browser = find_browser()
        checks.append((
            "Browser for HTML QA (optional)", "OK" if browser else "WARN",
            f"will use {browser}" if browser else "no Edge, Chrome or Chromium found: the HTML deck is built but not screenshot-checked",
        ))
    except ImportError as exc:
        checks.append(("Browser for HTML QA (optional)", "WARN", f"cannot check: {exc}"))
    try:
        from html_renderer import load_ttf_font

        load_ttf_font(12)
        checks.append(("Unicode font for previews (optional)", "OK", "found"))
    except Exception as exc:  # optional: previews only
        checks.append(("Unicode font for previews (optional)", "OK", f"not found ({exc}); previews disabled"))

    aptos, unread = aptos_font_lookup()
    if aptos:
        font_detail = f"found in {aptos}"
    elif unread:
        font_detail = ("not checked: these font folders exist but could not be read (a sandboxed agent?): " + "; ".join(unread)
                       + ". Ask the user whether Aptos is installed, or export one test slide from PowerPoint and look at its fonts")
    else:
        font_detail = ("not found in the font lists or folders: Editorial decks name Aptos Display and Aptos, and PowerPoint will "
                       "substitute another face and shift line breaks; install Microsoft 365 fonts, or set "
                       "`typography.font_family: Arial` in the brief (D-080). LibreOffice renders substitute it either way")
    checks.append(("Aptos font (Editorial decks)", "OK" if aptos else "WARN", font_detail))

    width = max(len(c[0]) for c in checks)
    for name, status, detail in checks:
        print(f"[{status}] {name.ljust(width)}  {detail}")
    ok = all(status != "FAIL" for _, status, _ in checks)
    warned = any(status == "WARN" for _, status, _ in checks)
    print(f"\nData Story Slide Deck doctor: {'ready' if ok and not warned else 'ready, with warnings' if ok else 'NOT ready'}  (plugin root: {PLUGIN_ROOT})")
    return 0 if ok else 1


# ==============================================================================
# workspace commands
# ==============================================================================

def cmd_init(workspace: Path) -> int:
    for sub in ("inputs", "artifacts", "renders", "output"):
        (workspace / sub).mkdir(parents=True, exist_ok=True)
    print(f"[OK] Workspace ready: {workspace.resolve()} (put reports and CSV files in inputs/)")
    return 0


def cmd_validate(workspace: Path, as_json: bool) -> int:
    import validate_spec

    argv = ["validate_spec.py", "--workspace", str(workspace)] + (["--json"] if as_json else [])
    sys.argv = argv
    return validate_spec.main()


def cmd_stamp(artifact: Path, gate: str, approved_by: str) -> int:
    from validate_spec import stamp_approval

    if gate == "G3":  # D-144: the owner approves pictures of exhibits that fit, never a description alone
        from g3_draft import g3_stamp_errors

        blocked = g3_stamp_errors(artifact)
        if blocked:
            for e in blocked:
                print(f"  ERROR: {e}")
            print("[ERROR] G3 not stamped: run `deckctl.py draft`, fix the draft and the plan, and show the owner the images.")
            return 1
    else:  # D-145: the owner approves the full source list (G1) and every tested comparison (G2)
        from source_trace import stamp_errors

        blocked = stamp_errors(artifact, gate)
        if blocked:
            for e in blocked:
                print(f"  ERROR: {e}")
            print(f"[ERROR] {gate} not stamped: run `deckctl.py trace`, settle the open points, and show the owner the list.")
            return 1
    try:
        digest = stamp_approval(artifact, gate, approved_by)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 1
    print(f"[OK] Stamped {gate} approval by '{approved_by}' on {artifact} (content_sha256={digest[:12]}…)")
    if gate == "G1":  # D-151: an approved list still says how much of it was closed by section
        from source_trace import approval_note

        note = approval_note(artifact)
        if note:
            print(f"[NOTE] {note}.")
    return 0


def qa_check(status: str, reason: str = "", **extra: object) -> Dict[str, object]:
    """One entry of `renders/qa_status.json` (D-118): `passed`, `failed` or `not_run`, with the reason when not passed."""
    entry: Dict[str, object] = {"status": status}
    if reason:
        entry["reason"] = reason
    entry.update(extra)
    return entry


def cmd_typography(workspace: Path, deck: Optional[Path] = None, checks: Optional[Dict[str, object]] = None) -> int:
    """Size floors per text role and delivery mode, text effects, fill+outline cards (PRIN-DSN-005, ANTI-DSN-002), and the
    design-system checks of Editorial decks (D-090)."""
    import yaml
    from design_qa import design_findings
    from pptx_qa import accessibility_warnings, inspect_pptx_diagrams, inspect_pptx_typography, placeholder_warnings, word_fit_warnings

    spec_path = workspace / "artifacts" / "slide_spec.yaml"
    spec = (yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}) if spec_path.exists() else {}
    deck_meta = spec.get("deck_meta") or {}
    mode = str(deck_meta.get("delivery_mode", "live"))
    deck = deck or workspace / "output" / "presentation.pptx"
    issues = inspect_pptx_typography(
        deck,
        mode,
        (deck_meta.get("theme_palette") or {}).get("background_hex", "#FFFFFF"),
        str(deck_meta.get("deck_language", "en")),
    )
    issues += inspect_pptx_diagrams(deck)
    design_errors, design_warnings = design_findings(deck, spec)  # D-090: Editorial decks only
    issues += design_errors
    for issue in issues:
        print(f"  ERROR: {issue}")
    warnings = placeholder_warnings(deck) + accessibility_warnings(deck) + word_fit_warnings(deck) + design_warnings
    for warning in warnings:
        print(f"[WARN] {warning}")
    label = "" if deck.name == "presentation.pptx" else f", {deck.name}"
    print(f"[{'OK' if not issues else 'FAIL'}] Typography QA ({mode}{label}): {len(issues)} issue(s)")
    if checks is not None:
        checks["typography"] = qa_check("failed" if issues else "passed", errors=len(issues), warnings=len(warnings))
    return 0 if not issues else 1


def cmd_digest(workspace: Path) -> int:
    """D-091: print the content digest of the slide spec; `deck-finisher` records it before its pass."""
    import yaml
    from spec_digest import content_digest

    spec_path = workspace / "artifacts" / "slide_spec.yaml"
    if not spec_path.exists():
        print(f"[ERROR] {spec_path} not found.", file=sys.stderr)
        return 2
    print(content_digest(yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}))
    return 0


def cmd_html_qa(workspace: Path, deck: Optional[Path] = None, checks: Optional[Dict[str, object]] = None) -> None:
    """D-048 X1: screenshot and measure the HTML deck; findings are warnings for the reviewer."""
    from html_qa import BrowserUnavailable, findings, html_qa

    deck = deck or workspace / "output" / "presentation.html"
    if not deck.exists():
        return
    checks = checks if checks is not None else {}
    try:
        report = html_qa(deck, workspace / "renders" / "html")
    except BrowserUnavailable as exc:
        print(f"[WARN] {exc}; open {deck.name} and check every slide yourself.")
        checks["html_qa"] = qa_check("not_run", str(exc))
        return
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"[WARN] HTML QA failed: {exc}")
        checks["html_qa"] = qa_check("not_run", f"HTML QA could not run: {exc}")
        return
    issues = findings(report)
    for line in issues:
        print(f"[WARN] {line}")
    slides = json.loads(report.read_text(encoding="utf-8")).get("slides") or []
    shot = sum(1 for s in slides if "no screenshot written" not in (s.get("issues") or []))
    if slides and not shot:
        print(f"[WARN] HTML QA wrote no screenshot; open {deck.name} and check every slide yourself.")
        checks["html_qa"] = qa_check("not_run", "the browser wrote no screenshot", slides=len(slides))
        return
    print(f"[OK] HTML QA screenshots written to {report.parent} ({len(issues)} finding(s))")
    checks["html_qa"] = qa_check("passed", warnings=len(issues), slides=len(slides), screenshots=shot, folder="renders/html")


QA_STATUS = "qa_status.json"
PRIMARY_DECK = "presentation.pptx"
LIVE_REVEAL_DECK = "presentation_live_reveal.pptx"


def renders_dir_for(workspace: Path, deck: Path) -> Path:
    """`renders/` for the standard deck; `renders/live_reveal/` (and so on) for every other deck."""
    if deck.name == PRIMARY_DECK:
        return workspace / "renders"
    stem = deck.stem[len("presentation_"):] if deck.stem.startswith("presentation_") else deck.stem
    return workspace / "renders" / stem


def qa_deck(workspace: Path, deck: Path, checks: Dict[str, object], required: bool) -> int:
    """Typography, renders and text bounds of one .pptx; every outcome is recorded in `checks` (D-118)."""
    import yaml
    from pptx_qa import reveal_plan_findings
    from pptx_renderer import load_spec_from_path
    from render_qa_pngs import RendererUnavailable, read_spec_digest_from_pptx, render_qa_pngs
    from spec_digest import deck_matches_spec

    spec_path = workspace / "artifacts" / "slide_spec.yaml"
    if not spec_path.exists() or not deck_matches_spec(read_spec_digest_from_pptx(deck), load_spec_from_path(spec_path)):
        checks["spec_digest"] = qa_check("failed", "built from another version of the slides, or of unknown provenance")
        for name in ("typography", "render", "text_bounds"):
            checks[name] = qa_check("not_run", "the deck does not match the current slide spec")
        if required:
            print(f"[ERROR] {deck.name} is stale or has unknown provenance; rebuild from the current slide spec before QA.")
            return 2
        rebuild = "build --live-reveal" if deck.name == LIVE_REVEAL_DECK else "build"
        print(f"[WARN] {deck.name} is from an older build and was not checked: rebuild it ({rebuild}) or delete it before anyone presents it.")
        return 0
    checks["spec_digest"] = qa_check("passed")
    rc = cmd_typography(workspace, deck, checks)
    primary = workspace / "output" / PRIMARY_DECK
    if deck.name == LIVE_REVEAL_DECK and primary.exists():
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
        errors, warnings = reveal_plan_findings(primary, deck, spec)
        for msg in errors:
            print(f"  ERROR: {msg}")
        for msg in warnings:
            print(f"[WARN] {msg}")
        checks["reveal_plan"] = qa_check("failed" if errors else "passed", errors=len(errors), warnings=len(warnings))
        rc = max(rc, 1 if errors else 0)
    renders = renders_dir_for(workspace, deck)
    try:
        manifest = render_qa_pngs(deck, renders)
    except RendererUnavailable as exc:
        if deck.name != PRIMARY_DECK:
            print(f"[WARN] {deck.name} was not rendered (no PowerPoint or LibreOffice); open it and step through every slide.")
            checks["render"] = qa_check("not_run", "no slide renderer: neither PowerPoint nor LibreOffice is available")
            checks["text_bounds"] = qa_check("not_run", "no PowerPoint render to measure")
            return rc
        # D-044: the deck stands; previews are labelled and never count as G4 evidence
        from html_renderer import export_slide_pngs

        export_slide_pngs(load_spec_from_path(spec_path), renders)
        print(f"[WARN] {exc}")
        print(
            "[WARN] renders/ holds Pillow previews (render_source: pillow_preview), not images of the .pptx. "
            "They are NOT G4 evidence: tell the user and ask them to open output/presentation.pptx and check every slide."
        )
        checks["render"] = qa_check("not_run", f"{exc} Pillow previews were written instead; they are not G4 evidence.", render_source="pillow_preview")
        checks["text_bounds"] = qa_check("not_run", "no PowerPoint render to measure")
        return rc
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        checks["render"] = qa_check("failed", str(exc))
        checks["text_bounds"] = qa_check("not_run", "no render to measure")
        return 2
    info = json.loads(manifest.read_text(encoding="utf-8"))
    source = info.get("render_source")
    print(f"[OK] QA renders written to {renders} ({manifest.name}, {source})")
    folder = renders.relative_to(workspace).as_posix() if renders.is_relative_to(workspace) else str(renders)
    checks["render"] = qa_check("passed", render_source=source, renderer=info.get("renderer"), slides=info.get("slide_count"), folder=folder)
    return max(rc, cmd_text_bounds(workspace, deck, renders, checks, source))


def qa_targets(workspace: Path, target: Optional[Path]) -> Tuple[List[Path], Optional[Path]]:
    """(.pptx decks, HTML deck) to check: `--target` alone, else every .pptx the last build recorded and the HTML deck."""
    out = workspace / "output"
    if target is not None:
        path = target if target.exists() or target.is_absolute() else out / target
        return ([], path) if path.suffix.lower() == ".html" else ([path], None)
    names = sorted(n for n in recorded_outputs(out) if n != PRIMARY_DECK and n.lower().endswith(".pptx") and (out / n).exists())
    html = out / "presentation.html"
    return [out / PRIMARY_DECK] + [out / n for n in names], (html if html.exists() else None)


def write_qa_status(workspace: Path, status: Dict[str, object], rc: int) -> None:
    """Write `renders/qa_status.json` and say in the terminal which checks did not run, and why."""
    status["exit_code"] = rc
    renders = workspace / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    (renders / QA_STATUS).write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    counts = {"passed": 0, "failed": 0, "not_run": 0}
    skipped = []
    for name, checks in status["files"].items():  # type: ignore[union-attr]
        for check, entry in checks.items():
            counts[entry["status"]] += 1
            if entry["status"] == "not_run":
                skipped.append(f"{name} {check}: {entry.get('reason', '')}")
    print(f"[INFO] QA status in renders/{QA_STATUS}: {counts['passed']} passed, {counts['failed']} failed, {counts['not_run']} not run.")
    for line in skipped:
        print(f"    not run: {line}")


def cmd_qa(workspace: Path, target: Optional[Path] = None) -> int:
    """QA every deck of the last build (D-118) and write `renders/qa_status.json`: per file and check, `passed`, `failed`
    or `not_run` with the reason. Exit codes are unchanged: 2 stale, missing or unrenderable, 1 check errors, else 0."""
    decks, html = qa_targets(workspace, target)
    for path in decks + ([html] if html is not None else []):
        if not path.exists():
            hint = "" if target is not None else "; run `deckctl.py build` first"
            print(f"[ERROR] {path} not found{hint}.", file=sys.stderr)
            return 2
    files: Dict[str, Dict[str, object]] = {}
    status: Dict[str, object] = {"generated_at": datetime.now().astimezone().isoformat(timespec="seconds"), "files": files}
    rc = 0
    for deck in decks:
        result = qa_deck(workspace, deck, files.setdefault(deck.name, {}), required=target is not None or deck.name == PRIMARY_DECK)
        rc = max(rc, result)
        if result == 2 and deck.name == PRIMARY_DECK:
            write_qa_status(workspace, status, rc)
            return rc
    if html is not None:
        cmd_html_qa(workspace, html, files.setdefault(html.name, {}))
    write_qa_status(workspace, status, rc)
    return rc


def cmd_text_bounds(
    workspace: Path, deck: Optional[Path] = None, renders: Optional[Path] = None,
    checks: Optional[Dict[str, object]] = None, render_source: Optional[str] = None,
) -> int:
    """D-113: TB1-TB5 from the text bounds PowerPoint measured; without them the overlap flag stays the reviewer's."""
    import yaml
    from text_bounds_qa import findings, load_bounds

    deck = deck or workspace / "output" / PRIMARY_DECK
    checks = checks if checks is not None else {}
    bounds = load_bounds(renders or workspace / "renders", deck)
    if bounds is None:
        print(
            "[WARN] No text bounds from PowerPoint (rendered with LibreOffice, or on macOS): clipping and overlap are not "
            "machine-checked; inspect every render yourself before setting rendered_png_qa.zero_text_overlap_or_clipping."
        )
        checks["text_bounds"] = qa_check("not_run", f"only PowerPoint on Windows measures text bounds (renderer: {render_source or 'unknown'})")
        return 0
    spec_path = workspace / "artifacts" / "slide_spec.yaml"
    spec = (yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}) if spec_path.exists() else {}
    lang = str((spec.get("deck_meta") or {}).get("deck_language", "en"))
    found = findings(bounds, lang)
    for _, msg in found["errors"]:
        print(f"  ERROR: {msg}")
    for _, msg in found["warnings"]:
        print(f"[WARN] {msg}")
    if found["line_breaks"]:
        print("[INFO] Line breaks to check for split compound words (LANG-VI), as slide: last syllable | first syllable:")
        for n, left, right in found["line_breaks"]:
            print(f"    slide {n}: {left} | {right}")
    frames = len(bounds.get("frames") or [])
    print(f"[{'OK' if not found['errors'] else 'FAIL'}] Text geometry (PowerPoint bounds, {frames} text frames): {len(found['errors'])} error(s)")
    checks["text_bounds"] = qa_check(
        "failed" if found["errors"] else "passed", errors=len(found["errors"]), warnings=len(found["warnings"]), frames=frames
    )
    return 0 if not found["errors"] else 1


def prebuild_errors(workspace: Path, *, fixture: bool = False) -> List[str]:
    """Validate data and approved upstream artifacts without requiring a finished G4 review."""
    from validate_spec import (parse_markdown_frontmatter, validate_context_brief,
                               validate_storyline, validate_slide_spec_file)

    errors = []
    if not (workspace / "inputs").is_dir():
        errors.append("Missing inputs/ directory; source verification is required before build.")
    if not fixture:
        for name, validator, statuses in (
            ("context_brief.md", validate_context_brief, ("status",)),
            ("storyline.md", validate_storyline, ("checkpoint_g2_status", "checkpoint_g3_status")),
        ):
            path = workspace / "artifacts" / name
            if not path.is_file():
                errors.append(f"Missing approved upstream artifact: {name}")
                continue
            result = validator(path)
            errors.extend(result["errors"])
            fm, _, _ = parse_markdown_frontmatter(path)
            for status in statuses:
                if (fm or {}).get(status) != "approved":
                    errors.append(f"{name}: {status} must be approved before build.")
    result = validate_slide_spec_file(workspace / "artifacts" / "slide_spec.yaml", workspace)
    errors.extend(result["errors"])
    for warning in result["warnings"]:
        print(f"[WARN] {warning}")
    return errors


def recorded_outputs(out: Path) -> Dict[str, str]:
    """Hashes of the decks the last `build` wrote (`output/build_manifest.json`); empty before the first one."""
    try:
        return dict(json.loads((out / BUILD_MANIFEST).read_text(encoding="utf-8")).get("outputs") or {})
    except (FileNotFoundError, ValueError, AttributeError):
        return {}


def keep_hand_edits(out: Path) -> List[Tuple[Path, Path]]:
    """D-062 R1: a deck changed since the last build (edited in PowerPoint) is copied aside before it is overwritten."""
    from spec_digest import file_sha256

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    kept = []
    for name, digest in recorded_outputs(out).items():
        path = out / Path(name).name
        if path.is_file() and file_sha256(path) != digest:
            copy = path.with_name(f"{path.stem}.edited-{stamp}{path.suffix}")
            shutil.copy2(path, copy)
            kept.append((path, copy))
    return kept


def record_outputs(out: Path, built: List[Path]) -> None:
    """Record the hashes of the decks just written; entries for decks this build did not touch are kept."""
    from spec_digest import file_sha256

    outputs = recorded_outputs(out)
    outputs.update({p.name: file_sha256(p) for p in built})
    (out / BUILD_MANIFEST).write_text(json.dumps({"outputs": outputs}, indent=2), encoding="utf-8")


def cmd_build(workspace: Path, live_reveal: bool, skip_qa: bool = False, *, fixture: bool = False) -> int:
    from html_renderer import compile_html
    from pptx_renderer import AXIS_NOTES, RENDER_WARNINGS, compile_pptx, load_spec_from_path

    spec_path = workspace / "artifacts" / "slide_spec.yaml"
    if not spec_path.exists():
        print(f"[ERROR] {spec_path} not found.", file=sys.stderr)
        return 2
    errors = prebuild_errors(workspace, fixture=fixture)
    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1
    spec = load_spec_from_path(spec_path)
    out = workspace / "output"
    for path, copy in keep_hand_edits(out):
        print(
            f"[WARN] {path.name} was changed after the last build. "
            f"The changed copy is kept as {copy}; the rebuilt deck does not contain those edits. "
            "Ask the user which edits to keep and carry them into artifacts/slide_spec.yaml."
        )
    AXIS_NOTES.clear()
    compile_pptx(spec, out / "presentation.pptx")
    compile_html(spec, out / "presentation.html")
    axis_notes = dict(AXIS_NOTES)  # before the reveal deck, whose steps can draw other ranges
    built = [out / "presentation.pptx"]
    if live_reveal:
        compile_pptx(spec, out / "presentation_live_reveal.pptx", expand_reveal=True)
        built.append(out / "presentation_live_reveal.pptx")
    record_outputs(out, built)
    print(f"[OK] Compiled {out / 'presentation.pptx'} and {out / 'presentation.html'}" + (" (+ live reveal deck)" if live_reveal else ""))
    for (output, slide_id, panel_id), text in axis_notes.items():  # D-143
        print(f"[AXIS] {output} {slide_id} {panel_id}: the value axis is drawn from {text}")
    if RENDER_WARNINGS:
        print(f"[WARN] {len(RENDER_WARNINGS)} rendering warning(s) above.")
    return cmd_typography(workspace) if skip_qa else cmd_qa(workspace)


def cmd_smoke(keep: Path | None) -> int:
    """Copy the bundled example, validate its slide spec against its inputs, build it, and QA-render if possible."""
    from render_qa_pngs import choose_renderers
    from validate_spec import validate_slide_spec_file

    tmp_ctx = None
    if keep:
        work = keep
        if work.exists():
            print(f"[ERROR] Smoke destination already exists: {work}. Choose a new directory; existing files are never replaced.")
            return 2
    else:
        tmp_ctx = tempfile.TemporaryDirectory(prefix="pai_smoke_")
        work = Path(tmp_ctx.name) / "quickstart"
    shutil.copytree(PLUGIN_ROOT / "examples" / "quickstart", work)
    try:
        res = validate_slide_spec_file(work / "artifacts" / "slide_spec.yaml", work)
        if not res["valid"]:
            for e in res["errors"]:
                print(f"  ERROR: {e}")
            print("[FAIL] smoke: example slide spec did not validate")
            return 1
        print(f"[OK] smoke: slide spec valid ({sum(res['machine_checks'].values())} machine checks)")
        has_renderer = bool(choose_renderers())
        # Bundled smoke is a synthetic spec-only fixture, not a human-approved deck.
        rc = cmd_build(work, live_reveal=False, skip_qa=not has_renderer, fixture=True)
        if rc != 0:
            print("[FAIL] smoke: build failed")
            return rc
        if not has_renderer:
            print("[WARN] smoke: no slide renderer (PowerPoint or LibreOffice) — skipped QA renders; see `deckctl.py doctor`.")
        pngs = sorted((work / "renders").glob("slide_*.png"))
        print(f"[OK] smoke passed: {work}" + (f" ({len(pngs)} QA renders)" if pngs else ""))
        return 0
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser(prog="deckctl.py", description="Data Story Slide Deck pipeline commands.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check the environment and plugin files.")
    p = sub.add_parser("init", help="Create a deck workspace.")
    p.add_argument("--workspace", type=Path, required=True)
    p = sub.add_parser("validate", help="Validate G1–G4 artifacts in a workspace.")
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("draft", help="Check and draw the planned charts and tables before G3 (artifacts/g3_draft.yaml).")
    p.add_argument("--workspace", type=Path, required=True)
    p = sub.add_parser("trace", help="Finished analysis: list every source statement and where it goes, test the comparisons, compare the final words (artifacts/source_trace.md).")
    p.add_argument("--workspace", type=Path, required=True)
    p = sub.add_parser("stamp", help="Record the user's approval of a gate artifact.")
    p.add_argument("--artifact", type=Path, required=True)
    p.add_argument("--gate", choices=["G1", "G2", "G3"], required=True)
    p.add_argument("--approved-by", required=True)
    p = sub.add_parser("build", help="Compile .pptx and .html, then render QA PNGs from the .pptx.")
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--live-reveal", action="store_true", help="Also write a progressive-reveal deck for live delivery.")
    p = sub.add_parser("qa", help="Check every deck of the last build (typography, renders, text bounds, HTML) and write renders/qa_status.json.")
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--target", type=Path, help="Check only this file (a name in output/, or a path).")
    p = sub.add_parser("digest", help="Print the content digest of artifacts/slide_spec.yaml (the finish pass records it first).")
    p.add_argument("--workspace", type=Path, required=True)
    p = sub.add_parser("smoke", help="Build the bundled quickstart example end to end.")
    p.add_argument("--keep", type=Path, help="Keep the smoke workspace at this path.")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.command == "doctor":
        return doctor()
    ensure_runtime()
    sys.path.insert(0, str(SCRIPTS_DIR))
    if args.command == "init":
        return cmd_init(args.workspace)
    if args.command == "validate":
        return cmd_validate(args.workspace, args.json)
    if args.command == "draft":
        from g3_draft import cmd_draft

        return cmd_draft(args.workspace)
    if args.command == "trace":
        from source_trace import cmd_trace

        return cmd_trace(args.workspace)
    if args.command == "stamp":
        return cmd_stamp(args.artifact, args.gate, args.approved_by)
    if args.command == "build":
        return cmd_build(args.workspace, args.live_reveal)
    if args.command == "qa":
        return cmd_qa(args.workspace, args.target)
    if args.command == "digest":
        return cmd_digest(args.workspace)
    return cmd_smoke(args.keep)


if __name__ == "__main__":
    sys.exit(main())
