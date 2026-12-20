---
id: PAT-TTL-002
title: Check Each Title Against Its Slide, and Vary Title Shapes Across the Deck
type: pattern
stage: TTL
origin: supplementary
sources: [SRC-SEC-030, SRC-SWD-005, SRC-SWD-010]
status: accepted
revised: "2026-12-09 (D-123 accepted)"
---

# `PAT-TTL-002` — Check Each Title Against Its Slide, and Vary Title Shapes Across the Deck

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.3 (its title, highlight, count-word and unit checks), for the `v0.2` batch review. It turns parts of the self-attested `G4.8` into machine checks. Thresholds are project heuristics to be set on our benchmarks, not the source's corpus figures (`CONF-024`).

## 1. Statement
A takeaway title makes claims a script can test against its own slide:
- **Every number in the title appears on the slide:** as a plotted value, a data label, a table cell or a basis card, not only in the source.
- **The accent marks what the title names:** the focal elements are the categories or series the title talks about, and nothing else.
- **A count word matches the count:** "three regions" means three focal elements, or three elements in all.
- **Units read as words in sentences:** "percentage points" / "điểm phần trăm" and "N times" / "gấp N lần" in titles and notes; the short forms ("pp", "Nx") only in labels; a bare "points" after a percentage difference is wrong.

Across the deck, titles share one grammar (`PRIN-STR-004`) but not one template: no single connector shape (", so", colon, dash, ", while", ", but"; VI: "nên", "do đó", "vì vậy", dấu hai chấm, gạch ngang, "trong khi", "nhưng") dominates, and the same shape does not run three titles in a row.

## 2. Why It Matters
The title is the one line many readers take away; when its number, its emphasis or its count does not match the chart, the reader either distrusts the slide or carries away a claim the evidence does not show (`SRC-SWD-005`, `SRC-SWD-010`). Today `G4.8` relies on the reviewer reading each slide; percentages are already machine-checked (`D-043`), but absolute numbers, accents and counts are not. A deck whose titles all follow one connector sounds generated and flattens the story, the same risk `ANTI-TTL-003` names for formula drama.

## 3. Agent Application
- **`deck-storyline-builder` (`G2`):** when drafting titles, vary the sentence shape; most titles should be one clause stating the finding.
- **`deck-builder`:** declare the numbers a title states (proposed `title_numbers[]`, each with the `source_cell_ref` it rests on) and, where the title counts things, a `count_word` value; keep the focal tier on exactly the elements the title names.
- **`deck-reviewer` (`G4.8`):** treat each warning as a prompt to fix the title or the chart, never to add a caveat (`D-035`).

## 4. Testable Checks
Proposed for `validate_spec.py` after acceptance, as warnings unless marked:
- **Title number shown (warning; an error once the benchmarks and the accepted pilot show no false positives, `D-121` §4):** each number in `takeaway_title` (years, quarters and "(1/2)" continuations excluded) matches a value or label on the slide within rounding.
- **Accent matches the title:** the focal categories or series are named in the title, and every category or series the title names in a comparison is focal or explicitly contrasted.
- **Count word:** a number word or digit before a plural noun in the title equals the count of focal elements or of all elements.
- **Unit wording:** "pp" or "Nx" in a sentence field; a bare "points"/"điểm" after a percentage difference.
- **Shape variety:** with eight or more content titles, one connector shape on more than about a quarter of them, or the same shape three times in a row (EN and VI lists above; thresholds to be confirmed on the benchmarks).

## 5. Good vs. Bad Example
- **Bad:** "Three stores missed target, so staffing must rise" over a chart where four stores are accented and the 18 % gap in the title is nowhere on the slide; the next two titles also use ", so".
- **Good:** "Three stores missed the wait-time target by 18 % or more" with exactly those three stores accented, each labelled with its gap, and the following title in a plain one-clause shape.

## 6. Related Cards
- `CHK-REV-002` — Checkpoint G4 Slide Hierarchy, Visual Emphasis, and Claim-vs-Evidence Audit Checklist
- `ANTI-TTL-003` — Formula Drama in Takeaway Titles
- `PRIN-STR-004` — Enforce Horizontal Logic Across Sequential Takeaway Titles
- `PAT-DSN-002` — Use Two-Tier Color Intensity and Shaded Deltas to Guide Focus
- `LANG-EN`, `LANG-VI` — English and Vietnamese Slide and Title Rules
