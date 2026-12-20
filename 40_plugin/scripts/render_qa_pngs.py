#!/usr/bin/env python3
"""
Authoritative G4 Visual QA Renderer (`40_plugin/scripts/render_qa_pngs.py`)

Renders `renders/slide_*.png` from the compiled `.pptx` itself (`D-020`, `D-044`), so `deck-reviewer`
inspects exactly what the user will open:
  1. the first available renderer converts the `.pptx` to PDF: Microsoft PowerPoint (Windows via COM,
     macOS via AppleScript; hidden and read-only), else headless LibreOffice (isolated temporary profile),
  2. `pypdfium2` rasterizes each page to a PNG at the requested width (default 1920px),
  3. `renders/render_manifest.json` records the renderer and source hashes so stale renders are detected.

`DATA_STORY_SLIDE_DECK_RENDERER=powerpoint|libreoffice|none` forces a renderer. LibreOffice is located via
`--soffice`, `DATA_STORY_SLIDE_DECK_SOFFICE`, `PATH`, or the standard install locations. With no renderer,
`RendererUnavailable` is raised and the caller falls back to labelled Pillow previews (not G4 evidence).

Usage:
  python 40_plugin/scripts/render_qa_pngs.py --pptx <deck.pptx> --png-dir <workspace>/renders [--renderer powerpoint|libreoffice]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from spec_digest import SPEC_DIGEST_PREFIX, file_sha256

RENDER_SOURCE = "pptx_libreoffice"  # kept for callers that pin LibreOffice (benchmarks)
POWERPOINT_RENDER_SOURCE = "pptx_powerpoint"
AUTHORITATIVE_RENDER_SOURCES = (POWERPOINT_RENDER_SOURCE, RENDER_SOURCE)  # D-044: renders of the real .pptx
RENDERERS = ("powerpoint", "libreoffice")
MANIFEST_NAME = "render_manifest.json"
TEXT_BOUNDS_NAME = "text_bounds.json"  # D-113: text bounds measured by PowerPoint
MAC_POWERPOINT_APP = "/Applications/Microsoft PowerPoint.app"


class RendererUnavailable(FileNotFoundError):
    """Neither PowerPoint nor LibreOffice can render the deck (D-044)."""

SOFFICE_CANDIDATES = [
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/usr/bin/soffice",
    "/usr/bin/libreoffice",
    "/usr/local/bin/soffice",
    "/snap/bin/libreoffice",
]


def find_soffice(explicit: Optional[str] = None) -> Optional[str]:
    """Return a usable LibreOffice `soffice` executable path, or None."""
    for cand in (explicit, os.environ.get("DATA_STORY_SLIDE_DECK_SOFFICE")):
        if cand and Path(cand).exists():
            return str(cand)
    for name in ("soffice", "libreoffice"):
        found = shutil.which(name)
        if found:
            return found
    for cand in SOFFICE_CANDIDATES:
        if Path(cand).exists():
            return cand
    return None


def find_powerpoint() -> bool:
    """True when Microsoft PowerPoint can be automated here (Windows COM class, or the macOS app and osascript)."""
    if sys.platform == "win32":
        try:
            import winreg

            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"PowerPoint.Application\CLSID"))
            return shutil.which("powershell") is not None
        except OSError:
            return False
    if sys.platform == "darwin":
        return Path(MAC_POWERPOINT_APP).exists() and shutil.which("osascript") is not None
    return False


def choose_renderers(preference: Optional[str] = None, soffice: Optional[str] = None) -> List[Tuple[str, Optional[str]]]:
    """Available renderers in the order to try: [(name, soffice path or None)]. Empty when none (or 'none' is forced)."""
    pref = (preference or os.environ.get("DATA_STORY_SLIDE_DECK_RENDERER") or "auto").strip().lower()
    if pref == "none":
        return []
    out: List[Tuple[str, Optional[str]]] = []
    for name in ([pref] if pref in RENDERERS else list(RENDERERS)):
        if name == "powerpoint" and find_powerpoint():
            out.append(("powerpoint", None))
        elif name == "libreoffice" and (exe := find_soffice(soffice)):
            out.append(("libreoffice", exe))
    return out


# PowerPoint opens a temporary copy read-only and windowless, closes only that presentation, and quits only an
# instance it started, so a deck the user has open is never touched.
WINDOWS_POWERPOINT_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$before = @(Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
  $pres = $app.Presentations.Open($env:PAI_PPTX, -1, 0, 0)
  $pres.SaveAs($env:PAI_PDF, 32)
  if ($env:PAI_BOUNDS) {
    # D-113: the ink box of every text frame after wrapping, and the text of each line
    $frames = New-Object System.Collections.Generic.List[object]
    $labels = New-Object System.Collections.Generic.List[object]
    foreach ($s in $pres.Slides) {
      $chartIndex = -1
      foreach ($sh in $s.Shapes) {
        if ($sh.HasChart) {
          # D-137: value labels and bars of clustered bar charts (51 column, 57 bar), in points inside the chart
          $chartIndex++
          try {
            $c = $sh.Chart
            if ($c.ChartType -eq 51 -or $c.ChartType -eq 57) {
              for ($q = 1; $q -le $c.SeriesCollection().Count; $q++) {
                $ser = $c.SeriesCollection($q); $vals = @($ser.Values)
                for ($k = 1; $k -le $vals.Count; $k++) {
                  $pt = $ser.Points($k)
                  if ($null -ne $vals[$k - 1] -and $pt.HasDataLabel) {
                    $d = $pt.DataLabel
                    $labels.Add([pscustomobject]@{
                      slide_index = $s.SlideIndex; chart = $chartIndex; series = $q - 1; point = $k - 1
                      horizontal = ($c.ChartType -eq 57); value = [double]$vals[$k - 1]; text = $d.Text
                      label = @($d.Left, $d.Top, $d.Width, $d.Height); bar = @($pt.Left, $pt.Top, $pt.Width, $pt.Height)
                    })
                  }
                }
              }
            }
          } catch { $labels.Add([pscustomobject]@{ slide_index = $s.SlideIndex; chart = $chartIndex; unread = "$_" }) }
        }
        $items = @($sh)
        if ($sh.Type -eq 6) { $items = @($sh.GroupItems) }
        foreach ($x in $items) {
          if ($x.HasTextFrame -and $x.TextFrame2.HasText) {
            $tr = $x.TextFrame2.TextRange
            $n = $tr.Lines().Count
            $lines = New-Object System.Collections.Generic.List[string]
            for ($i = 1; $i -le $n; $i++) { $lines.Add($tr.Lines($i, 1).Text) }
            $frames.Add([pscustomobject]@{
              slide_index = $s.SlideIndex; name = $x.Name; anchor = [int]$x.TextFrame2.VerticalAnchor
              left = $x.Left; top = $x.Top; width = $x.Width; height = $x.Height
              ink = @($tr.BoundLeft, $tr.BoundTop, $tr.BoundWidth, $tr.BoundHeight)
              lines = $lines.ToArray()
            })
          }
        }
      }
    }
    $out = [pscustomobject]@{ slide_width_pt = $pres.PageSetup.SlideWidth; slide_height_pt = $pres.PageSetup.SlideHeight; frames = $frames.ToArray(); chart_labels = $labels.ToArray() }
    [IO.File]::WriteAllText($env:PAI_BOUNDS, ($out | ConvertTo-Json -Depth 5), (New-Object Text.UTF8Encoding($false)))
  }
  Write-Output ('Microsoft PowerPoint ' + $app.Version)
} finally {
  if ($pres) { $pres.Close() }
  if ($before.Count -eq 0 -and $app.Presentations.Count -eq 0) { $app.Quit() }
  [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
"""

MAC_POWERPOINT_SCRIPT = """
on run argv
  set srcPath to item 1 of argv
  set pdfPath to item 2 of argv
  tell application "Microsoft PowerPoint"
    set wasRunning to running
    open POSIX file srcPath
    set p to active presentation
    save p in (POSIX file pdfPath) as save as PDF
    close p saving no
    set v to version
    if not wasRunning and (count of presentations) is 0 then quit
  end tell
  return "Microsoft PowerPoint " & v
end run
"""


def convert_with_powerpoint(pptx_path: Path, out_dir: Path, timeout_s: int = 300) -> Tuple[Path, str]:
    """Export the deck to PDF with PowerPoint itself; returns (pdf path, renderer version). On Windows the same session
    also writes `raw_text_bounds.json` into `out_dir` (D-113)."""
    src = out_dir / f"pai_render_{pptx_path.name}"
    shutil.copyfile(pptx_path, src)
    pdf_path = out_dir / (pptx_path.stem + ".pdf")
    if sys.platform == "win32":
        env = dict(os.environ, PAI_PPTX=str(src.resolve()), PAI_PDF=str(pdf_path.resolve()),
                   PAI_BOUNDS=str((out_dir / RAW_BOUNDS_NAME).resolve()))
        cmd = [shutil.which("powershell") or "powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", WINDOWS_POWERPOINT_SCRIPT]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s, env=env)
    else:  # macOS (unverified until tested on a Mac, D-044)
        cmd = ["osascript", "-e", MAC_POWERPOINT_SCRIPT, str(src.resolve()), str(pdf_path.resolve())]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    if proc.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"PowerPoint export failed (exit {proc.returncode}).\nstdout: {proc.stdout.strip()}\nstderr: {proc.stderr.strip()}")
    version = (proc.stdout.strip().splitlines() or ["Microsoft PowerPoint"])[-1]
    return pdf_path, version


RAW_BOUNDS_NAME = "raw_text_bounds.json"


def charts_by_slide(prs: Any) -> Dict[int, List[Any]]:
    """Charts of each slide (1-based) in shape order, the order PowerPoint lists them in."""
    return {n: [sh.chart for sh in s.shapes if getattr(sh, "has_chart", False) and sh.has_chart] for n, s in enumerate(prs.slides, 1)}


def _series_parts(ser: Any) -> Tuple[Dict[int, float], Dict[int, Any]]:
    """Cached values and custom data labels of a chart series, by point index."""
    from pptx.oxml.ns import qn

    values = {}
    for pt in ser.iterfind(f"{qn('c:val')}//{qn('c:pt')}"):
        try:
            values[int(pt.get("idx"))] = float(pt.findtext(qn("c:v")))
        except (TypeError, ValueError):
            continue
    labels = {int(d.find(qn("c:idx")).get("val")): d for d in ser.iterfind(f"{qn('c:dLbls')}/{qn('c:dLbl')}")}
    return values, labels


def libreoffice_copy(pptx_path: Path, out_dir: Path) -> Path:
    """The deck LibreOffice should draw (D-137). PowerPoint mirrors a data label's manual offset on a clustered bar with
    a negative value and LibreOffice does not, so those offsets are turned round in a temporary copy. Returns the deck
    itself when there is nothing to turn."""
    from pptx import Presentation
    from pptx.oxml.ns import qn

    prs = Presentation(str(pptx_path))
    turned = 0
    for charts in charts_by_slide(prs).values():
        for chart in charts:
            for bars in chart._chartSpace.iter(qn("c:barChart")):
                grouping = bars.find(qn("c:grouping"))
                if grouping is not None and grouping.get("val") != "clustered":
                    continue
                for ser in bars.iterfind(qn("c:ser")):
                    values, labels = _series_parts(ser)
                    for idx, label in labels.items():
                        if values.get(idx, 0.0) >= 0:
                            continue
                        for axis in label.xpath("./c:layout/c:manualLayout/c:x | ./c:layout/c:manualLayout/c:y"):
                            if float(axis.get("val")):
                                axis.set("val", f"{-float(axis.get('val')):.5f}")
                                turned += 1
    if not turned:
        return pptx_path
    folder = out_dir / "lo_copy"
    folder.mkdir(parents=True, exist_ok=True)
    copy = folder / pptx_path.name
    prs.save(str(copy))
    return copy


def normalise_chart_labels(raw: Any, pptx_path: Path, title_first: bool) -> Tuple[List[Dict[str, Any]], int]:
    """Outside-end value labels of clustered bars with the whisker beyond each bar end, and how many charts PowerPoint
    could not read (D-137)."""
    from pptx import Presentation
    from pptx.oxml.ns import qn

    items = [raw] if isinstance(raw, dict) else list(raw or [])
    if not items:
        return [], 0
    charts = charts_by_slide(Presentation(str(pptx_path)))
    out: List[Dict[str, Any]] = []
    unread = 0
    for item in items:
        if item.get("unread"):
            unread += 1
            continue
        try:
            ser = charts[item["slide_index"]][item["chart"]].plots[0].series[item["series"]]._element
        except (KeyError, IndexError):
            unread += 1
            continue
        _, labels = _series_parts(ser)
        pos = labels[item["point"]].find(qn("c:dLblPos")) if item["point"] in labels else None
        if pos is None or pos.get("val") != "outEnd":
            continue
        value = float(item["value"])
        side = "c:plus" if value >= 0 else "c:minus"
        reach = 0.0
        for pt in ser.iterfind(f"{qn('c:errBars')}/{qn(side)}//{qn('c:pt')}"):
            if int(pt.get("idx")) == item["point"]:
                reach = float(pt.findtext(qn("c:v")))
        n = int(item["slide_index"])
        out.append({
            "slide_number": n - 1 if title_first else n, "text": str(item.get("text", "")), "value": value,
            "horizontal": bool(item.get("horizontal")), "whisker": reach,
            "label": [round(float(v), 1) for v in item["label"]], "bar": [round(float(v), 1) for v in item["bar"]],
        })
    return out, unread


def normalise_text_bounds(raw_path: Path, pptx_path: Path, title_first: bool) -> Optional[Dict[str, Any]]:
    """Turn PowerPoint's raw dump into `text_bounds.json`: slide numbers as in the spec, values rounded to 0.1 pt so
    a re-render of the same deck gives the same file, and the hash of the measured .pptx (D-113)."""
    if not raw_path.exists():
        return None
    raw = json.loads(raw_path.read_text(encoding="utf-8-sig"))
    frames = raw.get("frames") or []
    if isinstance(frames, dict):
        frames = [frames]
    out = []
    for f in frames:
        lines = f.get("lines") or []
        if isinstance(lines, str):
            lines = [lines]
        idx = int(f.get("slide_index", 0))
        out.append({
            "slide_number": idx - 1 if title_first else idx,
            "name": f.get("name", ""),
            "anchor": f.get("anchor"),
            **{k: round(float(f.get(k, 0.0)), 1) for k in ("left", "top", "width", "height")},
            "ink": [round(float(v), 1) for v in (f.get("ink") or [])],
            "lines": [str(x) for x in lines],
        })
    chart_labels, unread = normalise_chart_labels(raw.get("chart_labels"), pptx_path, title_first)
    return {
        "measured_by": "Microsoft PowerPoint (TextFrame2.TextRange bounds)",
        "pptx_sha256": file_sha256(pptx_path),
        "slide_width_pt": round(float(raw.get("slide_width_pt", 960)), 1),
        "slide_height_pt": round(float(raw.get("slide_height_pt", 540)), 1),
        "frames": out,
        "chart_labels": chart_labels,
        "charts_not_measured": unread,
    }


def read_spec_digest_from_pptx(pptx_path: Path) -> Optional[str]:
    """Read the slide-spec digest that `pptx_renderer.py` embeds in the deck's core properties."""
    from pptx import Presentation

    ident = Presentation(str(pptx_path)).core_properties.identifier or ""
    return ident[len(SPEC_DIGEST_PREFIX):] if ident.startswith(SPEC_DIGEST_PREFIX) else None


def convert_pptx_to_pdf(soffice: str, pptx_path: Path, out_dir: Path, timeout_s: int = 240) -> Path:
    """Convert with an isolated LibreOffice profile so a running desktop instance cannot block the job. A failed first
    attempt is retried once the way a sandboxed agent got it to work (run 5 §5.5): the console binary on Windows, a
    temporary folder inside `out_dir`, and no hardware-accelerated drawing."""
    profile_dir = out_dir / "lo_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / (pptx_path.stem + ".pdf")

    def attempt(exe: str, env: Optional[Dict[str, str]]) -> subprocess.CompletedProcess:
        cmd = [
            exe,
            f"-env:UserInstallation={profile_dir.resolve().as_uri()}",
            "--headless",
            "--norestore",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_dir),
            str(pptx_path),
        ]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s, env=env)

    proc = attempt(soffice, None)
    if proc.returncode != 0 or not pdf_path.exists():
        first = proc
        local_tmp = out_dir / "lo_tmp"
        local_tmp.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, TMP=str(local_tmp), TEMP=str(local_tmp), TMPDIR=str(local_tmp), SAL_DISABLESKIA="1", SAL_DISABLEGL="1")
        console = Path(soffice).with_suffix(".com")
        proc = attempt(str(console) if os.name == "nt" and console.is_file() else soffice, env)
        if proc.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(
                f"LibreOffice conversion failed (exit {first.returncode}, then {proc.returncode} on the retry with a local "
                f"temporary folder and software drawing).\nstdout: {proc.stdout.strip()}\nstderr: {proc.stderr.strip()}"
            )
    return pdf_path


def opens_on_title_slide(pptx_path: Path) -> bool:
    """D-075: the deck's first slide is the unnumbered title slide (its title shape is `pai:deck_title`)."""
    try:
        from pptx import Presentation

        slides = Presentation(str(pptx_path)).slides
        return len(slides) > 0 and any(sh.name == "pai:deck_title" for sh in slides[0].shapes)
    except Exception:
        return False


def rasterize_pdf(pdf_path: Path, png_dir: Path, width_px: int, title_first: bool = False) -> List[Path]:
    """Rasterize every PDF page to `slide_NN.png` at exactly `width_px` wide. With `title_first` (D-075) page 1 is the
    unnumbered title slide, saved as `slide_00.png`, so `slide_NN.png` still matches `slide_number` NN."""
    import pypdfium2 as pdfium

    png_dir.mkdir(parents=True, exist_ok=True)
    for stale in png_dir.glob("slide_*.png"):
        stale.unlink()

    pdf = pdfium.PdfDocument(str(pdf_path))
    written: List[Path] = []
    try:
        for idx in range(len(pdf)):
            page = pdf[idx]
            page_w_pt, page_h_pt = page.get_size()
            target = (width_px, round(width_px * page_h_pt / page_w_pt))
            image = page.render(scale=width_px / page_w_pt).to_pil().convert("RGB")
            if image.size != target:  # pdfium rounds partial pixels up (e.g. 1920x1081)
                image = image.resize(target)
            out = png_dir / f"slide_{idx + (0 if title_first else 1):02d}.png"
            image.save(out, optimize=True)
            written.append(out)
            page.close()
    finally:
        pdf.close()
    return written


def soffice_version(soffice: str) -> str:
    # On Windows, soffice.exe is a GUI-subsystem binary that prints nothing; soffice.com writes to the console.
    console = Path(soffice).with_suffix(".com")
    exe = str(console) if Path(soffice).suffix.lower() == ".exe" and console.exists() else soffice
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60)
        return proc.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def render_qa_pngs(
    pptx_path: Path, png_dir: Path, width_px: int = 1920, soffice: Optional[str] = None, renderer: Optional[str] = None
) -> Path:
    """Render QA PNGs from `pptx_path` into `png_dir` with the first renderer that succeeds (D-044) and write the
    render manifest. Returns the manifest path; raises `RendererUnavailable` when no renderer is available."""
    candidates = choose_renderers(renderer, soffice)
    if not candidates:
        raise RendererUnavailable(
            "No slide renderer found: neither Microsoft PowerPoint nor LibreOffice is available (or DATA_STORY_SLIDE_DECK_RENDERER=none). "
            "The deck is built, but QA images of the real .pptx cannot be made; open output/presentation.pptx to check it (D-044)."
        )
    failures: List[str] = []
    for name, exe in candidates:
        try:
            with tempfile.TemporaryDirectory(prefix="pai_render_") as tmp:
                if name == "powerpoint":
                    pdf_path, version = convert_with_powerpoint(pptx_path, Path(tmp))
                    source = POWERPOINT_RENDER_SOURCE
                else:
                    pdf_path, version, source = convert_pptx_to_pdf(exe, libreoffice_copy(pptx_path, Path(tmp)), Path(tmp)), soffice_version(exe), RENDER_SOURCE
                title_first = opens_on_title_slide(pptx_path)
                pngs = rasterize_pdf(pdf_path, png_dir, width_px, title_first=title_first)
                bounds = normalise_text_bounds(Path(tmp) / RAW_BOUNDS_NAME, pptx_path, title_first) if name == "powerpoint" else None
            break
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
            failures.append(f"{name}: {exc}")
    else:
        raise RuntimeError("Every available renderer failed:\n" + "\n".join(failures))

    manifest = {
        "render_source": source,
        "renderer": version,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pptx_file": pptx_path.name,
        "pptx_sha256": file_sha256(pptx_path),
        "slide_spec_sha256": read_spec_digest_from_pptx(pptx_path),
        "width_px": width_px,
        "slide_count": len(pngs),
        "pngs": [{"file": p.name, "sha256": file_sha256(p)} for p in pngs],
    }
    bounds_path = png_dir / TEXT_BOUNDS_NAME
    if bounds is not None:
        bounds_path.write_text(json.dumps(bounds, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        manifest["text_bounds"] = {"file": TEXT_BOUNDS_NAME, "sha256": file_sha256(bounds_path), "frames": len(bounds["frames"])}
    elif bounds_path.exists():
        bounds_path.unlink()  # measured from an earlier render; never leave it beside new images
    if failures:
        manifest["renderer_fallback"] = failures
    manifest_path = png_dir / MANIFEST_NAME
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Render authoritative G4 QA PNGs from a compiled .pptx via PowerPoint or LibreOffice.")
    parser.add_argument("--pptx", type=Path, required=True, help="Compiled .pptx deck.")
    parser.add_argument("--png-dir", type=Path, required=True, help="Output directory (normally <workspace>/renders).")
    parser.add_argument("--width", type=int, default=1920, help="PNG width in pixels (default 1920).")
    parser.add_argument("--soffice", help="Path to the LibreOffice soffice executable.")
    parser.add_argument("--renderer", choices=["auto", *RENDERERS], help="Force a renderer (default: PowerPoint, then LibreOffice).")
    args = parser.parse_args()

    try:
        manifest_path = render_qa_pngs(args.pptx, args.png_dir, width_px=args.width, soffice=args.soffice, renderer=args.renderer)
    except (FileNotFoundError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    print(f"[OK] Rendered {manifest['slide_count']} QA PNG(s) from {args.pptx.name} -> {args.png_dir} ({manifest['renderer']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
