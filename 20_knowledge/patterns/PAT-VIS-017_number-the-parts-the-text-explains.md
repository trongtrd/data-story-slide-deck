---
id: PAT-VIS-017
title: Number the Parts of a Chart the Text Explains
type: pattern
stage: VIS
origin: supplementary
sources: [SRC-SEC-030, SRC-SWD-005]
status: accepted
revised: "2026-12-10 (D-123 accepted)"
---

# `PAT-VIS-017` — Number the Parts of a Chart the Text Explains

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.4 (its composition guide and the marks drawn in `renderer/pptx_render.py` at `2b393bc`), for the `v0.2` batch review. It extends `PAT-VIS-012` from one event to two or three separate points on one chart. No code is reused. The PowerPoint and HTML renderers draw the marks in the same change (`D-122` §2).

## 1. Statement
When the conclusion is about specific parts of a chart rather than the whole of it, and those parts need more words than a short note on the chart can hold, tie each part to its explanation by number:
- **Small numbered marks** (filled circles in the focal colour with a white digit) sit at the end of the bars they refer to, or a dashed outline in the focal colour surrounds a group of adjacent bars, with its number at one corner.
- **The matching text items carry the same numbers**, in the same order, in the side panel or the annotation list.
- **At most three numbers per chart**, each pointing at a different part; nothing else carries a mark.

When a short note fits beside the part, use `PAT-VIS-012` instead and skip the numbers.

## 2. Why It Matters
A side panel of three points beside a chart leaves the reader to work out which bars each point is about; when the points are about different parts, that guess is where the meaning gets lost. A number on the chart and the same number in the text makes the link without a leader line crossing the chart, and keeps the explanation out of the plot where it would cover data (`SRC-SWD-005`).

## 3. Agent Application
- **`deck-visual-planner` (`G3`):** choose numbered marks when the slide's text explains two or three distinct parts of one chart; name each part (a category, or a run of adjacent categories for an outline).
- **`deck-builder`:** write each part in a proposed `word_jobs.annotations[].marker` field (number and anchor category, or first and last category for an outline) and give the matching text item the same number.
- **Renderers (after acceptance, PowerPoint and HTML together, `D-122` §2; the Pillow previews may keep a simpler form):** draw marks only on single-series horizontal or vertical bar charts with no negative values and no reference line, where the position of a mark is unambiguous; anywhere else, fall back to `PAT-VIS-012` notes and warn. The marks count against the emphasis budget (`PRIN-DSN-008`): the focal tier and the marks point at the same elements.

## 4. Testable Checks
Proposed for `validate_spec.py` after acceptance, as warnings:
- **Pairs match:** every mark number has a text item with that number, and every numbered text item has a mark.
- **Anchors resolve:** each mark names a category of the chart; an outline names adjacent categories.
- **At most three:** more than three marks on one chart.
- **Supported chart:** marks on a chart type other than a single-series bar or column chart, or with negative values.
- **Not doubled:** a mark and a `PAT-VIS-012` note on the same element.

## 5. Good vs. Bad Example
- **Bad:** A bar chart of twelve districts with a side panel of three bullets ("strong growth in the new areas", "the centre has levelled off", "one outlier needs a check"); the reader cannot tell which bars each bullet means.
- **Good:** The same chart with a dashed outline numbered 1 around the four new districts, a mark 2 on the centre, a mark 3 on the outlier, and the side panel's bullets numbered 1, 2 and 3.

## 6. Related Cards
- `PAT-VIS-012` — Mark the Event That Explains the Data Right on the Chart
- `PRIN-DSN-008` — Use Few, Clearly Different Type Levels and Spend Bold and Capitals as a Limited Emphasis Budget
- `PAT-DSN-001` — Choose Between One-Sided and Two-Sided Layouts Based on Visual Pairing
- `PRIN-TTL-003` — Assign Every Text Element to One of the Seven Functional Word Jobs
