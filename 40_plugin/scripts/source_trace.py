#!/usr/bin/env python3
"""
Source trace (`D-145`): one list of what the source says, then one comparison of the final words with it.

For a finished analysis (`entry: compile`, `PRIN-AI-005`). `deckctl.py trace` writes `artifacts/source_trace.md`:

  G1  every statement of the files the decision units quote: in a unit, left out with a reason, or open
  G2  every claim that compares, beside the table rows it rests on and what those rows test
  G4  every sentence of the slides and notes beside its nearest source statement, with the words the source lacks

`validate` raises the same points as warnings. `deckctl.py stamp` refuses G1 while a statement is open and G2 while
a comparison is unchecked: the owner approves a full list, never a summary of one.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

TRACE_NAME = "source_trace.md"
VERDICTS = ("supported", "weak", "contradicted", "no_table")

REFERENCE_SECTION_RE = re.compile(r"^(?:references?|bibliography|works cited|acknowledge?ments?|tài liệu tham khảo|lời cảm ơn)\b", re.IGNORECASE)
FIELD_LINE_RE = re.compile(r"^\*\*[^*]{1,40}:\*\*|^\*\*[^*]{1,40}\*\*\s*:")  # "**Author:** …" above the first section
FIGURE_LINE_RE = re.compile(r"^(?:[*_]{1,2})?\[(.+)\](?:[*_]{1,2})?$|^!\[(.*?)\]\(.*\)$")
ABBREVIATION_RE = re.compile(r"(?:\b(?:et al|e\.g|i\.e|vs|approx|cf|no|fig|figs|st|dr|mr|mrs|ms|prof|tp|ths|ts|pgs|gs)|\bn\.\s?s|\b[A-Z])\.$", re.IGNORECASE)
SENTENCE_END_RE = re.compile(r"(?<=[.!?…])[\"”’)\]]*\s+(?=[\"“‘(\[]*[A-ZÀ-ỸĐ0-9])")
VIETNAMESE_RE = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]")

# A claim that compares: the table can support, weaken or contradict it
COMPARES_RE = {
    "en": re.compile(
        r"\b(?:more|less|fewer|larger|smaller|higher|lower|greater|stronger|weaker|better|worse|faster|slower|older|younger)\b(?![-‑])[^.;]*?\bthan\b"
        r"|(?<!at )\b(?:most|least)\s+(?!of\b|recent\b|people\b)\w+"
        r"|\b(?:highest|lowest|largest|smallest|strongest|weakest|biggest|larger|smaller|higher|lower|greater|stronger|weaker)\b(?![-‑])"
        r"|\b(?:similar|comparable|premium)\b|\bcompared (?:with|to)\b",
        re.IGNORECASE,
    ),
    "vi": re.compile(
        r"(?<!\w)(?:hơn(?!\s+(?:nữa|thế|là))|so với|tương đương|như nhau|bằng nhau|ngang nhau|giống nhau)(?!\w)"
        r"|(?<!\w)(?<!thống )(?<!duy )(?<!thứ )(?<!ít )nhất(?!\s+(?:là|định|thiết|quán|trí)(?!\w))(?!\w)"
        # D-151: a trend across groups, a multiple, a rank, a gap
        r"|(?<!\w)(?:tăng|giảm|cao|thấp|lớn|nhỏ|nhiều|ít|mạnh|yếu) dần(?!\w)|(?<!\w)càng\s[^.;]*?\scàng(?!\w)"
        r"|(?<!\w)gấp (?:đôi|rưỡi|ba|bốn|năm|nhiều|hơn|gần|khoảng|xấp xỉ|\d)|(?<!\w)(?:chênh lệch|cách biệt|khác biệt|không khác)(?!\w)"
        r"|(?<!\w)(?:(?:đứng|xếp) (?:đầu|cuối|thứ)|dẫn đầu)(?!\w)"
        # D-151: two groups set side by side by their numbers alone
        r"|(?<!\w)(?:tỷ lệ|tỉ lệ|con số|mức) này (?:ở|tại|của|lần lượt)(?!\w)|(?<!\w)trong khi\s[^.;]*?\d"
        r"|\d\s?% (?:ở|tại|của|trong)\s[^.;%]*?\d\s?% (?:ở|tại|của|trong)\s|(?<!\w)(?:ở|tại)\s[^;%]*?\d\s?%[^;%]*;\s*(?:ở|tại)\s[^;%]*?\d\s?%",
        re.IGNORECASE,
    ),
}
# "The strongest factor" holds when the largest row is significant, whatever the rows it is compared with
# "Hơn hai phần ba" says "over two thirds": a size, not a comparison
OVER_A_SHARE_RE = re.compile(r"(?<!\w)(?<!cao )(?<!thấp )(?<!nhiều )(?<!ít )(?<!lớn )(?<!nhỏ )hơn (?:(?:một )?nửa|(?:một|hai|ba|bốn|năm|sáu|bảy|tám|chín) phần \w+)(?!\w)", re.IGNORECASE)
LARGEST_RE = re.compile(r"\b(?:strongest|largest|biggest|greatest)\b|(?<!\w)(?:mạnh|lớn) nhất(?!\w)", re.IGNORECASE)
ALIKE_RE = re.compile(r"\bnot (?:statistically |significantly )+differ\w*|\b(?:similar|comparable|modest|small|no (?:clear |significant )?differences?)\b|(?<!\w)(?:tương đương|như nhau|không khác)(?!\w)", re.IGNORECASE)

# Words that claim more than most sources do; each is fine when the source uses it
STRONGER_RE = {
    "en": [(re.compile(p, re.IGNORECASE), name) for p, name in (
        (r"\bmust\b", "must"), (r"\bneeds? to\b", "need to"), (r"\b(?:has|have) to\b", "have to"), (r"\brequired to\b", "required to"),
        (r"\balways\b", "always"), (r"\bnever\b", "never"), (r"\bprov(?:e|es|ed|en|ing)\b", "prove"), (r"\bguarante\w+", "guarantee"),
        (r"\bensur(?:e|es|ed|ing)\b", "ensure"), (r"\boutweigh\w*", "outweigh"), (r"\bdominat\w+", "dominate"),
        (r"\boverwhelming(?:ly)?\b", "overwhelming"),
    )],
    "vi": [(re.compile(rf"(?<!\w)(?:{p})(?!\w)", re.IGNORECASE), name) for p, name in (
        (r"(?<!không )(?<!bên )(?<!tay )(?<!vừa )(?<!gặp )phải(?! chăng)", "phải"), (r"bắt buộc", "bắt buộc"), (r"luôn(?: luôn)?", "luôn"),
        (r"không bao giờ", "không bao giờ"), (r"chứng minh", "chứng minh"), (r"(?:bảo đảm|đảm bảo)", "bảo đảm"),
        (r"chắc chắn", "chắc chắn"), (r"vượt xa", "vượt xa"), (r"áp đảo", "áp đảo"),
    )],
}
# Who the result is about: a title never renames the people the source studied
PEOPLE_RE = {
    "en": re.compile(r"\b(voters|citizens|taxpayers|consumers|customers|buyers|shoppers|patients|students|workers|employees|residents|families|the public)\b", re.IGNORECASE),
    "vi": re.compile(r"(?<!\w)(cử tri|công dân|người nộp thuế|người tiêu dùng|khách hàng|người mua|bệnh nhân|sinh viên|học sinh|người lao động|nhân viên|cư dân|công chúng)(?!\w)", re.IGNORECASE),
}
APPROX_WORD = {
    "en": r"\b(?:about|around|nearly|almost|roughly|approximately|some|close to)\s+(?:an?\s+)?",
    "vi": r"(?<!\w)(?:khoảng|gần|xấp xỉ|ước tính|chừng|tầm)\s+",
}
SHARE_WORD = {
    "en": r"(?:one[- ])?(?:half|third|quarter|fifth|tenth)\b|(?:two|three|four)[- ](?:thirds|quarters|fifths|tenths)\b",
    "vi": r"(?:một nửa|nửa|(?:một|hai|ba|bốn) phần (?:ba|tư|năm|mười))(?!\w)",
}

WORD_RE = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")
STOPWORDS = set(
    "a an the and or but nor so yet of in on at by for from to into onto with without within across over under between among per as than then that "
    "this these those it its they them their there here is are was were be been being has have had do does did can could may might will would shall "
    "should must not no also both each every all any some more most less least very much many few other such same own only just about around who what "
    "which when where why how while whereas if because after before during until once we our you your he she his her i us "
    "và hoặc hay nhưng là của cho với từ đến trong ngoài trên dưới khi nếu thì mà để các những một được bị có không chưa đã đang sẽ cũng này đó kia "
    "ở theo về như vì nên do tại ra vào lên xuống rằng rất chỉ còn vẫn".split()
)
ADVERB_RE = {
    "en": re.compile(r"\b(?!(?:only|early|family|likely|unlikely|supply|apply|reply|rely|imply|multiply|monthly|quarterly|yearly|daily|weekly|"
                     r"hourly|july|italy|assembly|statistically|significantly|elderly|friendly|costly|timely|orderly|ally|fly|bully|anomaly)\b)\w{3,}ly\b", re.IGNORECASE),
    "vi": re.compile(r"(?<!\w)(?:dần dần|từng bước|tạm thời)(?!\w)", re.IGNORECASE),
}
CLAUSE_RE = re.compile(r"[.,;:!?()–—]+(?=\s|$)")


# ---- reading the source ----------------------------------------------------------------------------------------------

def plain(text: str) -> str:
    """Text as compared: no Markdown emphasis, one kind of quote, single spaces, no closing stop, lower case."""
    from validate_spec import quote_norm

    return quote_norm(re.sub(r"\*{1,3}|(?<!\w)_|_(?!\w)|`", "", str(text or ""))).rstrip(" .;:").casefold()


def sentences(text: str) -> List[str]:
    """Sentences of a paragraph; a full stop after an abbreviation ("et al.", "n.s.") does not end one."""
    out: List[str] = []
    for part in SENTENCE_END_RE.split(re.sub(r"\s+", " ", str(text or "")).strip()):
        if out and ABBREVIATION_RE.search(out[-1]):
            out[-1] = f"{out[-1]} {part}"
        elif part.strip():
            out.append(part.strip())
    return out


def read_statements(text: str) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """(statements, figure lines), each with its section heading. Questions, tables and reference lists are not statements."""
    statements: List[Tuple[str, str]] = []
    figures: List[Tuple[str, str]] = []
    section, level, skipped = "", 0, 0
    block: List[str] = []

    def close() -> None:
        for s in sentences(" ".join(block)):
            if not s.rstrip("\"”’)*_").endswith("?") and (len(WORD_RE.findall(s)) >= 4 or re.search(r"\d", s)):
                statements.append((section, s))
        block.clear()

    for raw in text.splitlines():
        line = raw.strip()
        head = re.match(r"^(#{1,6})\s+(.+)$", line)
        if head:
            close()
            level, section = len(head.group(1)), head.group(2).strip()
            if skipped and level > skipped:
                continue
            skipped = level if REFERENCE_SECTION_RE.match(section) else 0
            continue
        if skipped or not line or line.startswith("|") or re.fullmatch(r"[-*_=\s]{3,}", line) or (level <= 1 and FIELD_LINE_RE.match(line)):
            close()
            continue
        figure = FIGURE_LINE_RE.match(line)
        if figure:
            close()
            figures.append((section, (figure.group(1) or figure.group(2) or "").strip()))
            continue
        item = re.match(r"^(?:[-*+•]|\d+[.)])\s+(.*)$", line)
        if item:
            close()
            block.append(item.group(1))
        else:
            block.append(line.lstrip("> "))
    close()
    return statements, figures


def source_files(brief: Dict[str, Any], workspace: Path) -> List[str]:
    """The text files the decision units quote, relative to inputs/, in order of first use."""
    from validate_spec import REF_RE, compile_units

    out: List[str] = []
    for u in compile_units(brief).values():
        m = REF_RE.match(str(u.get("source_location") or "").strip())
        name = re.sub(r"^(?:\./)?inputs[/\\]", "", m.group("file").strip()).replace("\\", "/") if m else ""
        if name and name not in out and Path(name).suffix.lower() in (".md", ".txt") and (workspace / "inputs" / name).is_file():
            out.append(name)
    return out


def source_list(brief: Dict[str, Any], workspace: Path) -> Tuple[List[Dict[str, Any]], List[Dict[str, str]], List[str]]:
    """(statements with the units that hold them or the reason they are left out, figure lines, faults of `source_left_out`).
    `by_section` is the section an entry without `text` left out as a whole (D-151)."""
    from validate_spec import QUOTE_CUT_RE, compile_units, quote_source_text

    units = {name: plain(u.get("text", "")) for name, u in compile_units(brief).items()}
    pieces = {name: [p for part in QUOTE_CUT_RE.split(str(u.get("text", ""))) for p in map(plain, sentences(part)) if len(p.split()) >= 4]
              for name, u in compile_units(brief).items()}  # a quote that stops before the end of a sentence still holds it
    left: List[Tuple[str, str, str, str, str]] = []
    faults: List[str] = []
    raw = brief.get("source_left_out")
    if raw is not None and not isinstance(raw, list):
        faults.append("`source_left_out` must be a list.")
    for i, entry in enumerate(raw if isinstance(raw, list) else []):
        where = f"source_left_out[{i}]"
        if not isinstance(entry, dict) or not str(entry.get("source_location") or "").strip() or not str(entry.get("reason") or "").strip():
            faults.append(f"{where}: needs a `source_location` (a heading or one line) and the `reason` it stays out of the units.")
            continue
        held, problem = quote_source_text(workspace, str(entry["source_location"]))
        if held is None:
            faults.append(f"{where}: {problem}.")
            continue
        name = re.sub(r"^(?:\./)?inputs[/\\]", "", str(entry["source_location"]).split("!")[0].strip()).replace("\\", "/")
        if entry.get("text") and plain(entry["text"]) not in plain(held):
            faults.append(f"{where}: '{entry['text']}' is not in {entry['source_location']}.")
            continue
        left.append((name, plain(re.sub(r"(?m)^\s*(?:[-*+•]|\d+[.)])\s+", "", held)), plain(entry.get("text", "")), str(entry["reason"]).strip(),
                     str(entry["source_location"]).split("!", 1)[-1].strip()))
    left.sort(key=lambda x: not x[2])  # a reason given to one sentence goes before the reason of its section

    statements: List[Dict[str, Any]] = []
    figures: List[Dict[str, str]] = []
    for name in source_files(brief, workspace):
        found, drawn = read_statements((workspace / "inputs" / name).read_text(encoding="utf-8-sig"))
        figures += [{"file": name, "section": s, "text": t} for s, t in drawn]
        for section, text in found:
            key = plain(text)
            holders = [u for u in units if key and (key in units[u] or any(p in key for p in pieces[u]))]
            reason, whole = next(((why, "" if part else place) for f, held, part, why, place in left if f == name and key in held and (not part or part in key)), (None, ""))
            statements.append({"file": name, "section": section, "text": text, "units": holders, "left_out": None if holders else reason, "by_section": "" if holders else whole})
    closed: Dict[Tuple[str, str], int] = {}
    for s in statements:
        if s["by_section"]:
            closed[(s["file"], s["by_section"])] = closed.get((s["file"], s["by_section"]), 0) + 1
    for s in statements:  # a section of one sentence is that sentence
        if closed.get((s["file"], s["by_section"])) == 1:
            s["by_section"] = ""
    return statements, figures, faults


def sections_left_out(statements: List[Dict[str, Any]]) -> List[List[Any]]:
    """D-151: [section, file, statements closed, of them with a number, reason] for every section left out as a whole."""
    rows: Dict[Tuple[str, str], List[Any]] = {}
    for s in statements:
        if s["by_section"]:
            row = rows.setdefault((s["file"], s["by_section"]), [s["by_section"], s["file"], 0, 0, s["left_out"]])
            row[2] += 1
            row[3] += bool(re.search(r"\d", s["text"]))
    return list(rows.values())


def section_note(statements: List[Dict[str, Any]]) -> str:
    """One line for the owner: how much of the source was closed by section, unread one by one. Empty when nothing was."""
    rows = sections_left_out(statements)
    if not rows:
        return ""
    return (f"{sum(r[2] for r in rows)} of {len(statements)} source statements were left out by {len(rows)} section-wide reason(s), not one by one; "
            f"{sum(r[3] for r in rows)} of them hold a number")


def open_statements(brief: Dict[str, Any], workspace: Optional[Path]) -> List[str]:
    """G1: statements the owner would not see, because no unit holds them and nobody said why. One message per section."""
    if brief.get("entry") != "compile" or workspace is None:
        return []
    statements, _, faults = source_list(brief, workspace)
    out = [f"G1 [PRIN-AI-005 / D-145]: {f}" for f in faults]
    sections: Dict[Tuple[str, str], List[str]] = {}
    for s in statements:
        if not s["units"] and s["left_out"] is None:
            sections.setdefault((s["file"], s["section"]), []).append(s["text"])
    for (name, section), texts in sections.items():
        shown = "; ".join(f"“{short(t)}”" for t in texts[:3]) + (f"; … and {len(texts) - 3} more" if len(texts) > 3 else "")
        out.append(
            f"G1 [PRIN-AI-005 / D-145]: {len(texts)} statement(s) of '{section or 'the opening'}' in {name} are in no decision unit: {shown}. "
            "Add each to a unit, or list it in `source_left_out` with the reason."
        )
    return out


def short(text: str, limit: int = 90) -> str:
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def figure_number_warnings(brief: Dict[str, Any]) -> List[str]:
    """G1: a share that stands only in a figure's description is read by no check; a headline number is unit text."""
    from validate_spec import compile_units, text_holds

    units = compile_units(brief) if brief.get("entry") == "compile" else {}
    out = []
    for name, u in units.items():
        label = u.get("source_figure")
        for m in re.finditer(r"(\d[\d.,]*)\s?%(?!\s*(?:CI|confidence|interval|stacked|khoảng tin cậy|KTC))", label if isinstance(label, str) else "", re.IGNORECASE):
            if not any(text_holds(str(x.get("text", "")), m.group(1)) for x in units.values()):
                out.append(f"decision_units '{name}' [G1 / PRIN-AI-005 / D-145]: {m.group(0)} is only in `source_figure`; a number the source highlights belongs in a unit's `text`, where it is checked.")
    return out


# ---- claims that compare (G2) ----------------------------------------------------------------------------------------

def language_of(text: str) -> str:
    return "vi" if len(VIETNAMESE_RE.findall(text)) > 0.02 * max(len(text), 1) else "en"


def compares(sentence: str) -> bool:
    lang = language_of(sentence)
    return bool(COMPARES_RE[lang].search(OVER_A_SHARE_RE.sub("", sentence) if lang == "vi" else sentence))


def comparing_claims(brief: Dict[str, Any], workspace: Path) -> List[Tuple[str, str]]:
    """(unit, sentence) for every sentence of a critical unit that compares, when the inputs hold a table to test it."""
    from validate_spec import compile_units

    if not any((workspace / "inputs").rglob("*.csv")):
        return []
    return [(name, s) for name, u in compile_units(brief).items() if u.get("critical") is True
            for s in sentences(u.get("text", "")) if compares(s)]


def check_rows(check: Dict[str, Any], resolver: Any) -> Tuple[List[Tuple[str, Optional[float], str, str]], List[str]]:
    """([(cell, value, verdict, basis)], cells that hold no number). `verdict` is empty for a level or a table without a test."""
    from validate_spec import CELL_RE, LIST_RE, RANGE_RE, REF_RE, row_significance, significance_marks, source_cell_value

    raw = check.get("rows")
    found: List[Tuple[str, Optional[float], str, str]] = []
    bad: List[str] = []
    for ref in raw if isinstance(raw, list) else [raw] if raw else []:
        m = REF_RE.match(str(ref).strip())
        loc = m.group("loc").replace(" ", "") if m else ""
        span = RANGE_RE.match(loc)
        if span:
            r1, c1, r2, c2 = map(int, span.groups())
            cells = [f"R{r}C{c}" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
        else:
            cells = loc.split(",") if CELL_RE.match(loc) or LIST_RE.match(loc) else []
        if not cells:
            bad.append(str(ref))
        for cell in cells:
            full = f"{m.group('file').strip()}!{cell}"
            value = source_cell_value(resolver, full) if resolver is not None else None
            if value is None:
                bad.append(full)
                continue
            marks = significance_marks(resolver, full)
            tested = row_significance(resolver, full) if marks is None else ("significant" if marks[0] else "not_significant", value, "no stars" if not marks[0] else "stars")
            found.append((full, value, tested[0] if tested and tested[0] != "unclear" else "", tested[2] if tested else ""))
    return found, bad


def claim_check_issues(story: Dict[str, Any], brief: Dict[str, Any], workspace: Optional[Path]) -> Tuple[List[str], List[str]]:
    """G2: (what stops the stamp: a comparison nobody tested, or a doubt the owner has not settled; warnings on single checks)."""
    from validate_spec import SourceResolver, compile_units, states_non_significance

    if brief.get("entry") != "compile" or workspace is None or not (workspace / "inputs").is_dir():
        return [], []
    tag = "G2 [PRIN-AI-005 / D-145]"
    units = compile_units(brief)
    resolver = SourceResolver(workspace / "inputs")
    raw = story.get("claim_checks")
    blocking: List[str] = [] if raw is None or isinstance(raw, list) else [f"{tag}: `claim_checks` must be a list."]
    warnings: List[str] = []
    checks = [c for c in raw if isinstance(c, dict)] if isinstance(raw, list) else []
    corrections = story.get("corrections")
    olds = [plain(c.get("old", "")) for c in corrections if isinstance(c, dict) and c.get("old")] if isinstance(corrections, list) else []

    open_claims: Dict[str, List[str]] = {}
    for name, sentence in comparing_claims(brief, workspace):
        key = plain(sentence)
        if not any(str(c.get("unit")) == name and plain(c.get("claim")) and (plain(c["claim"]) in key or key in plain(c["claim"])) for c in checks):
            open_claims.setdefault(name, []).append(sentence)
    for name, texts in open_claims.items():
        blocking.append(
            f"{tag}: '{name}' compares, and no `claim_checks` entry tests it: {'; '.join(f'“{short(t)}”' for t in texts)}. "
            "Quote the claim, cite every table row it covers, and give the verdict."
        )

    for i, c in enumerate(checks):
        where = f"claim_checks[{i}] [G2 / PRIN-AI-005 / D-145]"
        claim, verdict, name = str(c.get("claim") or ""), c.get("verdict"), str(c.get("unit"))
        if name not in units:
            warnings.append(f"{where}: '{name}' is no unit of the brief's `decision_units`.")
            continue
        if not plain(claim) or plain(claim) not in plain(units[name].get("text", "")):
            warnings.append(f"{where}: the claim is not in the text of '{name}'; quote the source's words.")
        if verdict not in VERDICTS:
            blocking.append(f"{where}: `verdict` must be one of {VERDICTS} (found '{verdict}').")
            continue
        rows, bad = check_rows(c, resolver)
        if bad:
            warnings.append(f"{where}: no number at {', '.join(bad[:4])}{' …' if len(bad) > 4 else ''}.")
        if verdict != "no_table" and not rows:
            blocking.append(f"{where}: cite the table rows behind “{short(claim)}” in `rows`, or set `verdict: no_table`.")
            continue
        failed = [(ref, value, basis) for ref, value, found, basis in rows if found in ("not_significant", "weak")]
        tested = [r for r in rows if r[2]]
        if failed and LARGEST_RE.search(claim) and max(tested, key=lambda r: abs(r[1]))[2] == "significant":
            failed = []
        if verdict == "supported" and failed and not states_non_significance(claim) and not ALIKE_RE.search(claim):
            blocking.append(
                f"{where}: 'supported', but {len(failed)} of the {len(rows)} cited rows are not significant "
                f"({'; '.join(f'{ref} {value:+g}, {basis}' for ref, value, basis in failed[:4])}{'; …' if len(failed) > 4 else ''}): “{short(claim)}”. "
                "Set `weak` or `contradicted` and ask the owner."
            )
        if verdict in ("weak", "contradicted") and not str(c.get("owner_decision") or "").strip():
            key = plain(claim)
            if not any(o in key or key in o for o in olds):
                blocking.append(f"{where}: '{verdict}' needs the owner: log a `corrections[]` entry, or record their words in `owner_decision`: “{short(claim)}”.")
    return blocking, warnings


# ---- words (G1 to G4) ------------------------------------------------------------------------------------------------

def stem(word: str) -> str:
    """A rough stem: enough to see 'introduce' in 'introducing' and 'owner' in 'owners'."""
    word = re.sub(r"['’]s$", "", word.casefold())
    return word if VIETNAMESE_RE.search(word) or len(word) < 5 else word[:5]


def stems(text: str) -> Set[str]:
    return {stem(p) for w in WORD_RE.findall(str(text or "")) for p in re.split(r"[-‑]", w) if p.casefold() not in STOPWORDS and len(p) > 1}


def allowed_text(brief: Dict[str, Any], story: Dict[str, Any], workspace: Optional[Path]) -> str:
    """Everything the source says, plus the corrections the owner saw."""
    from validate_spec import compile_units

    parts = [str(u.get("text", "")) for u in compile_units(brief).values()]
    if workspace is not None:
        parts += [(workspace / "inputs" / n).read_text(encoding="utf-8-sig") for n in source_files(brief, workspace)]
    corrections = story.get("corrections")
    parts += [str(c.get("new", "")) for c in corrections if isinstance(c, dict)] if isinstance(corrections, list) else []
    return "\n".join(parts)


def stronger_words(text: str, source: str, lang: str) -> List[str]:
    """Words in `text` that claim more than the source, which never uses them. Empty when the two languages differ."""
    if lang not in STRONGER_RE or language_of(source) != lang:
        return []
    return [m.group(0) for rx, _ in STRONGER_RE[lang] if (m := rx.search(str(text or ""))) and not rx.search(source)]


def renamed_people(text: str, source: str, population: str, lang: str) -> List[str]:
    if lang not in PEOPLE_RE or language_of(source) != lang:
        return []
    known = f"{source} {population}".casefold()
    return [w for w in dict.fromkeys(PEOPLE_RE[lang].findall(str(text or ""))) if w.casefold() not in known]


def dropped_approximation(title: str, texts: Iterable[str], lang: str) -> Optional[str]:
    """'Half of renters' where the source says 'around half': the share, when the title states it bare."""
    if lang not in APPROX_WORD:
        return None
    token = rf"({SHARE_WORD[lang]}|\d[\d.,]*\d|\d)"
    approx = re.compile(APPROX_WORD[lang] + token, re.IGNORECASE)
    bare = approx.sub(" ", str(title or ""))
    for text in texts:
        for m in approx.finditer(str(text or "")):
            share = m.group(1).rstrip(".,")
            if not re.search(r"(?<!\w)(?<!\d[.,])" + re.escape(share) + r"(?!\w|[.,]\d)", str(text).replace(m.group(0), " ", 1), re.IGNORECASE) and re.search(
                r"(?<!\w)(?<!\d[.,])" + re.escape(share) + r"(?!\w|[.,]\d)", bare, re.IGNORECASE
            ):
                return m.group(0).strip()
    return None


def big_idea_warnings(brief: Dict[str, Any], workspace: Optional[Path]) -> List[str]:
    """G1: the Big Idea says no more than the source, about the same people."""
    if brief.get("entry") != "compile":
        return []
    lang = str((brief.get("delivery_metadata") or {}).get("deck_language", "en"))
    text = str((brief.get("big_idea") or {}).get("sentence", ""))
    return word_warnings("big_idea.sentence [G1 / PRIN-AI-005 / D-145]", text, allowed_text(brief, {}, workspace), str(brief.get("analysed_population", "")), lang)


def word_warnings(where: str, text: str, source: str, population: str, lang: str, people: bool = True) -> List[str]:
    out = [f"{where}: '{w}' claims more than the source, which never says it; use the source's wording: “{short(text)}”." for w in stronger_words(text, source, lang)]
    if people:
        out += [f"{where}: '{w}' are not the people the source describes; name them as the source does: “{short(text)}”." for w in renamed_people(text, source, population, lang)]
    return out


def title_warnings(story: Dict[str, Any], brief: Dict[str, Any], titles: List[str], workspace: Optional[Path]) -> List[str]:
    """G2: each title against the source's words, and against the units its slide carries."""
    from validate_spec import compile_units, slide_numbers_of

    if brief.get("entry") != "compile" or not titles:
        return []
    lang = str(story.get("deck_language") or (brief.get("delivery_metadata") or {}).get("deck_language", "en"))
    source, units = allowed_text(brief, story, workspace), compile_units(brief)
    out: List[str] = []
    for n, title in enumerate(titles, start=1):
        where = f"Storyline Slide {n} [G2 / PRIN-AI-005 / D-145]"
        out += word_warnings(where, title, source, str(brief.get("analysed_population", "")), lang)
        mapped = [str(units[str(m.get("unit"))].get("text", "")) for m in story.get("unit_map") or [] if isinstance(m, dict)
                  and str(m.get("unit")) in units and n in slide_numbers_of(m.get("slides"))] if isinstance(story.get("unit_map"), list) else []
        share = dropped_approximation(title, mapped, lang)
        if share:
            out.append(f"{where}: the source says '{share}', the title states it as exact: “{short(title)}”.")
    return out


# ---- the final words (G4) --------------------------------------------------------------------------------------------

QUIET_PLACES = re.compile(r"implementation_steps|summary_points|source_footnote|axis|categories|formatted_label|series_name|chart_title|threshold|shaded|stack_total|column_heading")


def slide_texts(slide: Dict[str, Any]) -> List[Tuple[str, str]]:
    """(place, text) of every statement on the slide and in its notes; axis texts and data labels are not statements."""
    from validate_spec import audience_facing_strings

    out = [(loc, text) for loc, text in audience_facing_strings(slide) if not QUIET_PLACES.search(loc)]
    jobs = slide.get("word_jobs") or {}
    for key, parts in (("implementation_steps", ("title", "description")), ("summary_points", ("lead", "detail"))):
        out += [(f"{key}[{i}].{part}", str(card.get(part) or "")) for i, card in enumerate(jobs.get(key) or []) if isinstance(card, dict) for part in parts]
    table = slide.get("table_spec") or {}
    out += [("table_spec", str(cell["text"])) for row in table.get("rows") or [] if isinstance(row, dict)
            for cell in (row.get("cells") or {}).values() if isinstance(cell, dict) and len(WORD_RE.findall(str(cell.get("text", "")))) >= 4]
    for i, step in enumerate((slide.get("progressive_reveal") or {}).get("reveal_steps") or []):
        out.append((f"speaker_notes[{i}]", str(step.get("speaker_notes", ""))))
    return [(loc, text) for loc, text in out if text.strip()]


def corrected(text: str, story: Dict[str, Any]) -> str:
    """A unit's text with the owner-approved corrections put in."""
    from validate_spec import quote_norm, whole_part_re

    text = quote_norm(text)
    corrections = story.get("corrections")
    for c in corrections if isinstance(corrections, list) else []:
        if isinstance(c, dict) and c.get("old") and c.get("new"):
            text = whole_part_re(str(c["old"])).sub(lambda _, new=str(c["new"]): quote_norm(new), text)
    return text


def units_by_slide(story: Dict[str, Any], brief: Dict[str, Any]) -> Dict[int, List[str]]:
    from validate_spec import compile_units, slide_numbers_of

    units = compile_units(brief)
    out: Dict[int, List[str]] = {}
    for m in story.get("unit_map") if isinstance(story.get("unit_map"), list) else []:
        if isinstance(m, dict) and m.get("omitted") is not True and str(m.get("unit")) in units:
            for n in slide_numbers_of(m.get("slides")):
                out.setdefault(n, []).append(str(m["unit"]))
    return out


def neighbours(text: str, word: str) -> List[Set[str]]:
    """For each use of `word`: the stems of the words next to it in its clause, up to three each side."""
    out = []
    for clause in CLAUSE_RE.split(str(text)):
        for m in re.finditer(r"(?<!\w)" + re.escape(word) + r"(?!\w)", clause, re.IGNORECASE):
            near = WORD_RE.findall(clause[: m.start()])[-3:] + WORD_RE.findall(clause[m.end():])[:3]
            out.append(stems(" ".join(near)))
    return out


def moved_adverbs(source: str, texts: List[Tuple[str, str]], lang: str) -> List[Tuple[str, str, str]]:
    """(adverb, place, text) where an adverb the source also uses now stands beside none of the words it qualified there."""
    out = []
    for word in dict.fromkeys(w.casefold() for w in (ADVERB_RE[lang].findall(source) if lang in ADVERB_RE else [])):
        there = set().union(*neighbours(source, word) or [set()])
        if there:
            out += [(word, loc, text) for loc, text in texts if any(near and not near & there for near in neighbours(text, word))]
    return out


def replaced_words(correction: Dict[str, Any], keep: str, lang: str) -> List[str]:
    """What a correction took out: its words (pairs of syllables in Vietnamese) that neither the new wording nor `keep` uses."""
    old, new = plain(correction.get("old", "")), f"{plain(correction.get('new', ''))} {plain(keep)}"
    if lang == "vi":
        words = WORD_RE.findall(old)
        pairs = [f"{a} {b}" for a, b in zip(words, words[1:]) if a not in STOPWORDS and b not in STOPWORDS]
        return [p for p in dict.fromkeys(pairs) if p not in new]
    kept = stems(new)
    return [w for w in dict.fromkeys(WORD_RE.findall(old)) if len(w) > 3 and w not in STOPWORDS and not stems(w) & kept]


def final_word_warnings(brief: Dict[str, Any], story: Dict[str, Any], slides: List[Dict[str, Any]], deck_lang: str, workspace: Optional[Path]) -> List[str]:
    """G4: the words on the slides and in the notes against the source and against each correction."""
    from validate_spec import compile_units, slide_numbers_of

    if brief.get("entry") != "compile":
        return []
    units, mapped = compile_units(brief), units_by_slide(story, brief)
    source = allowed_text(brief, story, workspace)
    same_language = language_of(source) == deck_lang
    by_number = {s.get("slide_number"): s for s in slides}
    out: List[str] = []
    for s in slides:
        texts = slide_texts(s)
        tag = "[G4.8 / PRIN-AI-005 / D-145]"
        for loc, text in texts:
            out += word_warnings(f"{s.get('slide_id')}.{loc} {tag}", text, source, str(brief.get("analysed_population", "")), deck_lang, people=loc == "takeaway_title")
        if not same_language:
            continue
        for name in mapped.get(s.get("slide_number"), []):
            if units[name].get("critical") is True:
                unit_text = corrected(units[name].get("text", ""), story)
                for word, loc, text in moved_adverbs(unit_text, texts, deck_lang):
                    out.append(f"{s.get('slide_id')}.{loc} {tag}: '{word}' no longer stands by the words it qualifies in '{name}'; check what it now modifies: “{short(text)}”.")
    corrections = story.get("corrections")
    for i, c in enumerate(corrections if isinstance(corrections, list) and same_language else []):
        if not isinstance(c, dict) or not c.get("old") or not c.get("new"):
            continue
        for n in slide_numbers_of(c.get("affected_slides")):
            if n not in by_number:
                continue
            keep = " ".join(corrected(units[u].get("text", ""), story) for u in mapped.get(n, []))
            gone = replaced_words(c, keep, deck_lang)
            for loc, text in slide_texts(by_number[n]):
                back = [w for w in gone if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", plain(text))]
                if back:
                    out.append(f"{by_number[n].get('slide_id')}.{loc} [G4.8 / PRIN-AI-005 / D-145]: '{', '.join(back)}' is wording that corrections[{i}] took out: “{short(text)}”.")
    return out


# ---- the document ----------------------------------------------------------------------------------------------------

def cell(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip()


def table(head: List[str], rows: List[List[Any]]) -> List[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows] + [""]


def final_word_rows(brief: Dict[str, Any], story: Dict[str, Any], slides: List[Dict[str, Any]], statements: List[Dict[str, Any]]) -> List[List[Any]]:
    """Each sentence of the deck beside the source statement nearest to it: first among its slide's units, else anywhere."""
    from validate_spec import compile_units

    units, mapped = compile_units(brief), units_by_slide(story, brief)
    everywhere = [(f"#{i}", s["text"]) for i, s in enumerate(statements, start=1)]
    rows = []
    for slide in slides:
        n = slide.get("slide_number")
        near = [(u, t) for u in mapped.get(n, []) for t in sentences(corrected(units[u].get("text", ""), story))]
        for loc, text in slide_texts(slide):
            for sentence in sentences(text):
                words = stems(sentence)
                if len(words) < 3:
                    continue
                score = lambda pair, bonus: (len(words & stems(pair[1])) / len(words) + bonus, pair)  # noqa: E731
                best = max([score(p, 0.1) for p in near] + [score(p, 0.0) for p in everywhere], key=lambda x: x[0], default=(0.0, ("", "")))
                where, said = best[1]
                held = stems(said)
                added = [w for w in dict.fromkeys(WORD_RE.findall(sentence)) if stems(w) - held]
                close = best[0] >= 0.3
                rows.append([n, loc, sentence, f"{where}: {said}" if close else "none close", ", ".join(added) if close else "all"])
    return rows


def write_trace(workspace: Path) -> Tuple[Path, List[str]]:
    """Write `artifacts/source_trace.md` with every part the workspace is ready for: (path, open points)."""
    import yaml
    from validate_spec import SourceResolver, compile_units, load_context_brief_fm, load_storyline_fm, parse_markdown_frontmatter, storyline_titles

    brief, story = load_context_brief_fm(workspace), load_storyline_fm(workspace)
    statements, figures, _ = source_list(brief, workspace)
    units = compile_units(brief)
    lang = str((brief.get("delivery_metadata") or {}).get("deck_language", "en"))
    issues = open_statements(brief, workspace) + figure_number_warnings(brief) + big_idea_warnings(brief, workspace)
    in_units = sum(bool(s["units"]) for s in statements)
    left = sum(s["left_out"] is not None for s in statements)
    by_section = sections_left_out(statements)
    whole = sum(r[2] for r in by_section)
    critical = sum(u.get("critical") is True for u in units.values())
    doc = [
        "# Source trace", "", "Written by `deckctl.py trace`; run it again instead of editing it.", "",
        "## 1. What the source says", "",
        f"{len(statements)} statements: {in_units} in decision units, {left} left out with a reason"
        + (f" ({left - whole} one by one, {whole} in {len(by_section)} whole section(s))" if whole else "") + f", {len(statements) - in_units - left} open. "
        f"{len(units)} decision units, {critical} critical.", "",
    ]
    if by_section:
        doc += ["### Sections left out as a whole", "",
                "One reason closes every sentence below that no unit holds. Ask the owner to confirm each row; a sentence the decision needs goes into a unit.", ""]
        doc += table(["Section", "File", "Statements closed", "With a number", "Reason"], by_section)
    places: Dict[Tuple[str, str], List[List[Any]]] = {}
    for i, s in enumerate(statements, start=1):
        goes = ", ".join(f"`{u}`{' (critical)' if units[u].get('critical') is True else ''}" for u in s["units"])
        places.setdefault((s["file"], s["section"]), []).append([i, s["text"], goes or (f"left out: {s['left_out']}" if s["left_out"] else "**OPEN**")])
    for (name, section), rows in places.items():
        doc += [f"**{section or 'Opening'}** (`{name}`)", ""] + table(["#", "Statement", "Where it goes"], rows)
    if units and not statements:
        doc += ["No unit quotes a `.md` or `.txt` file, so the list is empty: put the source's text in one, and compare the two by eye.", ""]
    drawn = [[f"`{n}`", u["source_figure"]] for n, u in units.items() if u.get("source_figure")] + [["in the source", f["text"]] for f in figures]
    if drawn:
        doc += ["### Figures and tables of the source, by label and form", ""] + table(["Unit", "Figure"], drawn)

    claims = comparing_claims(brief, workspace) if units and (workspace / "inputs").is_dir() else []
    if claims:
        resolver = SourceResolver(workspace / "inputs")
        checks = [c for c in story.get("claim_checks") or [] if isinstance(c, dict)] if isinstance(story.get("claim_checks"), list) else []
        doc += ["## 2. Claims that compare, against their table rows", ""]
        rows = []
        for name, sentence in claims:
            key = plain(sentence)
            hits = [c for c in checks if str(c.get("unit")) == name and plain(c.get("claim")) and (plain(c["claim"]) in key or key in plain(c["claim"]))]
            for c in hits or [{}]:
                by_file: Dict[str, List[str]] = {}
                for ref, value, verdict, basis in check_rows(c, resolver)[0]:
                    by_file.setdefault(ref.split("!")[0].split("/")[-1], []).append(
                        f"{ref.split('!')[1]} {value:{'+g' if verdict else 'g'}}" + (f" ({verdict.replace('_', ' ')}, {basis})" if verdict else ""))
                shown = ". ".join(f"{name}: {'; '.join(cells)}" for name, cells in by_file.items())
                rows.append([f"`{name}`", sentence, shown or "—", c.get("verdict") or "**OPEN**", c.get("owner_decision") or ""])
        doc += table(["Unit", "Claim", "Rows", "Verdict", "Owner"], rows)
    story_path, spec_path = workspace / "artifacts" / "storyline.md", workspace / "artifacts" / "slide_spec.yaml"
    if story_path.is_file():
        blocking, warns = claim_check_issues(story, brief, workspace)
        issues += blocking + warns + title_warnings(story, brief, storyline_titles(parse_markdown_frontmatter(story_path)[1]), workspace)
    if spec_path.is_file():
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
        slides = [s for s in list(spec.get("slides") or []) + list(spec.get("appendix_slides") or []) if isinstance(s, dict)]
        doc += ["## 3. Final words against the source", "",
                "The source statement is the nearest one, with corrections put in. The last column lists words it does not hold: each is a rewording, a number "
                "from a table, or a claim the source does not make.", ""]
        doc += table(["Slide", "Place", "On the slide or in the notes", "Nearest source statement", "Not in it"], final_word_rows(brief, story, slides, statements))
        issues += final_word_warnings(brief, story, slides, lang, workspace)
    doc += ["## Open points", ""] + ([f"- {i}" for i in issues] or ["- None."]) + [""]
    path = workspace / "artifacts" / TRACE_NAME
    path.write_text("\n".join(doc), encoding="utf-8", newline="\n")
    return path, issues


def cmd_trace(workspace: Path) -> int:
    """Exit 0 when nothing is open, 1 with open points, 2 when the deck does not start from a finished analysis."""
    from validate_spec import load_context_brief_fm

    brief = load_context_brief_fm(workspace)
    if brief.get("entry") != "compile":
        print("[SKIP] No source trace: the brief does not set `entry: compile`.")
        return 2
    path, issues = write_trace(workspace)
    for i in issues:
        print(f"[WARN] {i}")
    note = section_note(source_list(brief, workspace)[0])
    if note:
        print(f"[NOTE] {note}. See 'Sections left out as a whole' in the trace and ask the owner to confirm them.")
    print(f"[OK] {path}: {len(issues)} open point(s)")
    return 1 if issues else 0


def approval_note(artifact: Path) -> str:
    """`section_note` for the brief being stamped at G1; empty for a deck that does not start from a finished analysis."""
    from validate_spec import load_context_brief_fm

    workspace = artifact.resolve().parent.parent
    brief = load_context_brief_fm(workspace)
    return section_note(source_list(brief, workspace)[0]) if brief.get("entry") == "compile" else ""


def stamp_errors(artifact: Path, gate: str) -> List[str]:
    """Why G1 or G2 cannot be stamped: part of the source, or a comparison, was never put in front of the owner."""
    from validate_spec import load_context_brief_fm, parse_markdown_frontmatter

    workspace = artifact.resolve().parent.parent
    if not artifact.is_file() or artifact.resolve().parent.name != "artifacts":
        return []
    brief = load_context_brief_fm(workspace)
    if gate == "G1":
        return open_statements(brief, workspace)
    return claim_check_issues(parse_markdown_frontmatter(artifact)[0] or {}, brief, workspace)[0] if gate == "G2" else []
