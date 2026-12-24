#!/usr/bin/env python3
"""
G3 draft (`D-144`): draw the planned charts and tables before the owner approves the visual plan.

`deck-visual-planner` writes the selected exhibits to `artifacts/g3_draft.yaml`, with the fields of `slide_spec.yaml`:

  slides:
  - slide_number: 3            # title, language, delivery mode and colours come from the storyline and the brief
    layout_spec: {layout_type: two_sided_paired_views}
    visual_spec: {panels: [...]}     # or table_spec; plus word_jobs for cards, axis titles and a callout

`deckctl.py draft` checks them with the builder's own rules, draws them with the builder's own renderer into
`renders/g3_draft/`, and `deckctl.py stamp --gate G3` refuses a plan whose exhibits were not drawn or do not fit.
"""

from __future__ import annotations

import copy
import json
import re
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from spec_digest import file_sha256

DRAFT_NAME = "g3_draft.yaml"
DRAFT_DIR = "g3_draft"
STATUS_NAME = "draft_status.json"
AFTER_G3 = ("claim_evidence_contract", "speaker notes")  # warnings about fields the builder writes after G3
SEEN_PARTS = ("annotations", "recommendation_callout", "recommendation_line", "takeaway_title", "reading_note")  # beside the panels
COLOUR_RULES = ("[G4.6", "[WCAG AA]", "[PRIN-DSN-006")


def planned_exhibits(body: str) -> Dict[int, Dict[str, Any]]:
    """Rows of the G3 table whose selected option names a chart family or a data table."""
    from validate_spec import approved_plan

    return {n: row for n, row in approved_plan(body).items() if row["families"] or "data_table" in row["layouts"]}


def draft_deck_meta(brief: Dict[str, Any], own: Dict[str, Any]) -> Dict[str, Any]:
    """The deck settings that change size and colour, from the brief; `own` (the draft's `deck_meta`) wins."""
    from pptx_renderer import COLOUR_KIT_PATHS

    path = next((p for p in COLOUR_KIT_PATHS if p.exists()), None)
    data = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path else {}
    delivery = brief.get("delivery_metadata") or {}
    colours = (brief.get("brand_profile") or {}).get("palette") or {}
    meta = {
        "deck_id": "g3-draft", "delivery_mode": delivery.get("delivery_mode", "live"), "deck_language": delivery.get("deck_language", "en"),
        "target_format": "pptx", "design_system": "editorial", "colour_kit": colours.get("colour_kit", "orange"), **own,
    }
    neutrals = data.get("neutrals") or {}
    kit = (data.get("kits") or {}).get(str(meta["colour_kit"])) or {}
    mode = "standalone" if meta["delivery_mode"] == "standalone" else "live"

    def tone(value: Any, default: str) -> str:
        return str((value.get(mode) if isinstance(value, dict) else value) or default)

    meta.setdefault("theme_palette", {
        "background_hex": neutrals.get("background", "#FFFFFF"),
        "text_primary_hex": neutrals.get("text_primary", "#1F2937"),
        "text_muted_hex": neutrals.get("text_muted", "#6B7280"),
        "panel_highlight_bg_hex": neutrals.get("card_fill", "#F3F4F6"),
        "greyscale_baseline": {
            "context_series_hex": tone(neutrals.get("context_grey"), "#9E9E9E"), "context_line_width_pt": 1.5,
            "axis_and_grid_hex": neutrals.get("axis_and_grid", "#D1D5DB"), "gridline_hex": neutrals.get("gridline", "#E5E7EB"),
        },
        "two_tier_accent": {
            "primary_focal_hex": kit.get("focal") or colours.get("focal_accent_primary_hex") or "#D95F02", "primary_focal_line_width_pt": 3.25,
            "secondary_tint_hex": tone(kit.get("tier2"), str(colours.get("focal_accent_secondary_hex") or "#FBB070")),
            "shaded_delta_fill_hex": kit.get("shade") or "#F3F4F6",
        },
    })
    return meta


def load_draft(workspace: Path) -> Tuple[Dict[str, Any], str, List[str]]:
    """(the draft completed into a drawable spec, the storyline body, errors that stop the drawing)."""
    from validate_spec import load_context_brief_fm, parse_markdown_frontmatter

    story = workspace / "artifacts" / "storyline.md"
    path = workspace / "artifacts" / DRAFT_NAME
    if not story.is_file():
        return {}, "", [f"{story} not found; the G3 draft follows the storyline's G3 table."]
    body = parse_markdown_frontmatter(story)[1]
    if not path.is_file():
        return {}, body, [f"{path} not found: write the selected chart or table of each planned slide there, with the fields of slide_spec.yaml (D-144)."]
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return {}, body, [f"{path} is not valid YAML: {exc}"]
    slides = raw.get("slides") if isinstance(raw, dict) else None
    if not isinstance(slides, list) or not slides or not all(isinstance(s, dict) and isinstance(s.get("slide_number"), int) for s in slides):
        return {}, body, [f"{path}: `slides` must be a list, each with its `slide_number`."]
    from validate_spec import approved_plan

    plan = approved_plan(body)
    errors = []
    numbers = [s["slide_number"] for s in slides]
    if len(set(numbers)) != len(numbers):
        errors.append(f"{path}: a `slide_number` appears twice.")
    for s in slides:
        s.setdefault("slide_id", f"slide_{s['slide_number']:02d}")
        s.setdefault("arc_stage", "rising_action")
        s.setdefault("layout_spec", {})
        jobs = s["word_jobs"] = dict(s.get("word_jobs") or {})
        jobs["takeaway_title"] = {"text": (plan.get(s["slide_number"]) or {}).get("title", ""), **(jobs.get("takeaway_title") or {})}
    meta = draft_deck_meta(load_context_brief_fm(workspace), dict(raw.get("deck_meta") or {}))
    appendix = [s for s in slides if s["arc_stage"] == "appendix"]
    return {"schema_version": "1.0", "deck_meta": meta, "slides": [s for s in slides if s not in appendix], "appendix_slides": appendix}, body, errors


def draft_slides(spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Every draft slide in drawing order."""
    return list(spec.get("slides") or []) + list(spec.get("appendix_slides") or [])


def schema_errors(slides: List[Dict[str, Any]]) -> List[str]:
    """The exhibit fields against the slide_spec schema (panels and table only; the rest comes after G3)."""
    from jsonschema import Draft202012Validator
    from validate_spec import SCHEMA_CANDIDATES, first_existing

    doc = yaml.safe_load(first_existing(SCHEMA_CANDIDATES).read_text(encoding="utf-8"))
    defs = doc.get("$defs") or {}
    table = defs["Slide"]["properties"]["table_spec"]
    out = []
    for slide in slides:
        parts = [(f"panels[{i}]", p, {"$ref": "#/$defs/ChartPanel"}) for i, p in enumerate((slide.get("visual_spec") or {}).get("panels") or [])]
        parts += [("table_spec", slide["table_spec"], table)] if slide.get("table_spec") else []
        for name, part, schema in parts:
            for err in Draft202012Validator({**schema, "$defs": defs}).iter_errors(part):
                out.append(f"{slide['slide_id']}.{'.'.join([name] + [str(p) for p in err.path])}: {err.message}")
    return out


def plan_errors(plan: Dict[int, Dict[str, Any]], slides: List[Dict[str, Any]]) -> List[str]:
    """The table the owner reads and the picture the owner sees must be the same exhibit, in full."""
    from validate_spec import shown_cards, shown_values

    by_number = {s["slide_number"]: s for s in slides}
    out = [f"slide {n} [G3 / D-144]: the plan has an exhibit, the draft has none; add it to {DRAFT_NAME}." for n in sorted(set(plan) - set(by_number))]
    for n, row in sorted(plan.items()):
        s = by_number.get(n)
        if s is None:
            continue
        diffs = []
        drawn = {p.get("chart_family") for p in (s.get("visual_spec") or {}).get("panels") or []}
        layout = s["layout_spec"].get("layout_type")
        if row["families"] and drawn - row["families"]:
            diffs.append(f"chart {', '.join(sorted(str(f) for f in drawn - row['families']))} in the draft, {' or '.join(sorted(row['families']))} in the plan")
        if row["layouts"] and layout not in row["layouts"]:
            diffs.append(f"layout {layout} in the draft, {' or '.join(sorted(row['layouts']))} in the plan")
        for key, count, what in (("values", shown_values(s), "plotted value(s) or numeric cell(s)"), ("cards", shown_cards(s), "text card(s) or strip(s)")):
            if row[key] is None and count:
                diffs.append(f"the draft shows {count} {what}; write `{key}: {count}` in the plan")
            elif row[key] is not None and row[key] != count:
                diffs.append(f"`{key}: {row[key]}` in the plan, but the draft shows {count} {what}")
        if diffs:
            out.append(f"{s['slide_id']} [G3 / D-138 / D-144]: plan and draft differ: {'; '.join(diffs)}.")
    return out


def build_rule_issues(spec: Dict[str, Any], workspace: Path) -> Tuple[List[str], List[str]]:
    """D-151: what the build's own `validate` says about the parts the owner sees in the draft: (errors, warnings).
    Errors on fields the builder writes after G3 are left out, and so are warnings that are not about colour."""
    from validate_spec import validate_slide_spec_dict

    parts = {s["slide_id"]: {*SEEN_PARTS, *(str(p.get("panel_id", "")) for p in (s.get("visual_spec") or {}).get("panels") or [])} for s in draft_slides(spec)}

    def seen(message: str) -> bool:
        where = message.split(" ", 1)[0].rstrip(":")
        slide, _, rest = where.partition(".")
        return any(tag in message for tag in COLOUR_RULES) or where == "deck_meta.theme_palette" or re.split(r"[.\[]", rest)[0] in parts.get(slide, ())

    res = validate_slide_spec_dict(copy.deepcopy(spec), DRAFT_NAME, workspace)
    return [e for e in res["errors"] if seen(e)], [w for w in res["warnings"] if any(tag in w for tag in COLOUR_RULES)]


def check_draft(workspace: Path) -> Tuple[Dict[str, Any], List[str], List[str]]:
    """(drawable spec, errors, warnings). Errors block the G3 stamp; the owner sees the warnings with the images."""
    from pptx_renderer import category_label_issues
    from validate_spec import (
        SourceResolver, estimates_left_out_warnings, load_context_brief_fm, new_result, panel_finding_checks,
        research_panel_issues, table_checks,
    )

    spec, body, errors = load_draft(workspace)
    if errors:
        return spec, errors, []
    warnings: List[str] = []
    slides, meta = draft_slides(spec), spec["deck_meta"]
    errors += plan_errors(planned_exhibits(body), slides)
    bad = schema_errors(slides)
    if bad:
        return spec, errors + bad, warnings  # the checks and the drawing below need valid fields
    inputs = workspace / "inputs"
    resolver = SourceResolver(inputs) if inputs.is_dir() else None
    research = bool(load_context_brief_fm(workspace).get("study_design"))
    for s in slides:
        s_id, layout = s["slide_id"], str(s["layout_spec"].get("layout_type", ""))
        panels = (s.get("visual_spec") or {}).get("panels") or []
        if s.get("table_spec"):
            table_checks(s, s_id, s["arc_stage"] != "appendix", meta["delivery_mode"], meta["deck_language"],
                         s["word_jobs"]["takeaway_title"]["text"], resolver, new_result(DRAFT_NAME, "g3_draft"), errors, warnings, meta)
        if not panels:
            continue
        panel_finding_checks(s, s_id, layout, panels, meta["deck_language"], meta["delivery_mode"], errors, warnings)
        found = research_panel_issues(s_id, s, resolver, research)
        errors += found[0]
        warnings += found[1]
        for p in panels:
            for ser in p.get("series") or []:
                for dp in ser.get("data_points") or []:
                    if resolver is None or dp.get("estimate_id"):
                        continue
                    status, msg = resolver.check(str(dp.get("source_cell_ref", "")), dp.get("value"), str(dp.get("formatted_label", "")), dp.get("aggregation"), dp.get("source_unit_factor"))
                    if status != "ok":
                        (errors if status == "error" else warnings).append(f"{s_id}.{p.get('panel_id')}[{dp.get('category')}] [G4.9]: {msg}.")
    errors += estimates_left_out_warnings(slides, resolver)
    found = build_rule_issues(spec, workspace)
    errors += found[0]
    warnings += found[1]
    try:
        errors += [f"[G3 / D-144] {message}" for _, message in category_label_issues(spec)]
    except Exception as exc:  # noqa: BLE001 - whatever stops the drawing here would stop the build
        errors.append(f"[G3 / D-144] the draft could not be drawn ({type(exc).__name__}: {exc}).")
    return spec, list(dict.fromkeys(errors)), [w for w in dict.fromkeys(warnings) if not any(x in w for x in AFTER_G3)]


def draw_draft(workspace: Path, spec: Dict[str, Any]) -> Tuple[List[str], Optional[str]]:
    """Draw the draft into `renders/g3_draft/`: (image names by slide number, why there are none)."""
    from pptx_renderer import compile_pptx
    from render_qa_pngs import RendererUnavailable, render_qa_pngs

    out = workspace / "renders" / DRAFT_DIR
    out.mkdir(parents=True, exist_ok=True)
    for stale in [*out.glob("slide_*.png"), out / "draft.pptx"]:
        stale.unlink(missing_ok=True)
    deck = compile_pptx(spec, out / "draft.pptx")
    names = []
    with tempfile.TemporaryDirectory(prefix="pai_draft_") as tmp:
        try:
            render_qa_pngs(deck, Path(tmp))
        except (RendererUnavailable, RuntimeError) as exc:
            return [], str(exc)
        for s, png in zip(draft_slides(spec), sorted(Path(tmp).glob("slide_*.png"))):
            names.append(f"slide_{s['slide_number']:02d}.png")
            (out / names[-1]).write_bytes(png.read_bytes())
    return names, None


def cmd_draft(workspace: Path) -> int:
    """Check and draw the G3 draft. Exit 0 when every planned exhibit fits, 1 with errors, 2 when there is nothing to draw."""
    spec, errors, warnings = check_draft(workspace)
    images: List[str] = []
    reason: Optional[str] = None
    if draft_slides(spec):
        try:
            images, reason = draw_draft(workspace, spec)
        except Exception as exc:  # noqa: BLE001 - a label that does not fit stops the builder; the message is already an error
            reason = f"{type(exc).__name__}: {exc}"
            if not errors:
                errors.append(f"[G3 / D-144] the draft could not be drawn ({reason}).")
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warnings:
        print(f"[WARN] {w}")
    if not draft_slides(spec):
        return 2
    out = workspace / "renders" / DRAFT_DIR
    out.mkdir(parents=True, exist_ok=True)
    (out / STATUS_NAME).write_text(json.dumps({
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "draft_sha256": file_sha256(workspace / "artifacts" / DRAFT_NAME),
        "errors": errors, "warnings": warnings, "images": images, "no_images_reason": reason,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if images:
        print(f"[OK] Draft images in {out}: {', '.join(images)}")
    else:
        print(f"[WARN] No draft images: {reason}" + (f" Show the owner {out / 'draft.pptx'} instead." if (out / "draft.pptx").is_file() else ""))
    print(f"[{'FAIL' if errors else 'OK'}] G3 draft: {len(draft_slides(spec))} slide(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


def g3_stamp_errors(storyline: Path) -> List[str]:
    """Why G3 cannot be stamped yet: an exhibit in the plan was not drawn, changed since the images, or does not fit."""
    from validate_spec import parse_markdown_frontmatter

    workspace = storyline.resolve().parent.parent
    if not storyline.is_file() or not planned_exhibits(parse_markdown_frontmatter(storyline)[1]):
        return []
    errors = check_draft(workspace)[1]
    if errors:
        return errors
    try:
        status = json.loads((workspace / "renders" / DRAFT_DIR / STATUS_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        status = {}
    if status.get("draft_sha256") != file_sha256(workspace / "artifacts" / DRAFT_NAME):
        return [f"{DRAFT_NAME} changed after its images were drawn; run `deckctl.py draft` and show the owner the new images."]
    return []
