---
id: PAT-DSN-009
title: Vary Conclusion Devices and Layouts Across the Deck, Never the Chart Form for Its Own Sake
type: pattern
stage: DSN
origin: supplementary
sources: [SRC-SEC-030, SRC-SWD-004]
status: accepted
revised: "2026-12-10 (D-123 accepted; D-126 provenance)"
---

# `PAT-DSN-009` — Vary Conclusion Devices and Layouts Across the Deck, Never the Chart Form for Its Own Sake

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.4 (variety limits found through its author's user reviews), for the `v0.2` batch review. Thresholds are provisional project heuristics: the benchmarks were measured first (`D-122` §1), but with 3-5 content slides each they are too short to calibrate a share on, so the levels follow this card's wording (most slides, three in a row, fifteen or more slides) and apply only to decks larger than any benchmark (`CONF-024`, `D-125`). Chart forms stay governed by `CONF-007` and `D-053`.

## 1. Statement
A deck where every slide closes the same way reads as a template, and the audience stops seeing the device. Vary the parts of the slide that frame the evidence:
- **Conclusion device:** the element that states what the chart means (a recommendation callout, an annotation on the chart, a recommendation line, a side panel, or nothing beyond the title) is not the same on most slides, and the same device does not close three slides in a row.
- **Layout:** in a deck of fifteen or more content slides, no single layout type fills most of them.
- **Value rows:** side panels that repeat label, number and bar rows appear on a minority of slides and not on two in a row.

This rule never applies to the chart form: the form follows the message (`PRIN-VIS-001`, `PRIN-VIS-002`), and a justified form may repeat across parallel slides (`CONF-007`).

## 2. Why It Matters
Repetition of the frame makes slides look alike even when their findings differ, which hides the turns of the story (`PRIN-STR-003`). Varying how the conclusion is delivered (sometimes a note on the bar, sometimes a callout, sometimes the title alone) keeps the audience reading. Varying the chart type instead would trade clarity for novelty, which SWD rejects (`SRC-SWD-004`).

## 3. Agent Application
- **`deck-visual-planner` (`G3`):** when planning the deck, choose the conclusion device per slide from the message: an annotation when one place on the chart carries the point (`PAT-VIS-012`), a callout when the slide leads to an action, nothing extra when the title suffices. Show the device sequence with the slide plan.
- **`deck-builder`:** keep parallel slides parallel (same form, same device) when they are meant to be compared; variety applies across sections, not inside a parallel set.
- **`deck-reviewer` (`G4`):** read a deck-level variety warning as a prompt to look for slides where another device fits the message better, never to change a chart form.

## 4. Testable Checks
Proposed for `validate_spec.py` after acceptance, as deck-level warnings. Each threshold `T` below is set from the benchmarks and the showcase before the check lands (`D-122` §1):
- **Device share:** one conclusion device on more than `T_device` of content slides (title-only slides not counted).
- **Device run:** the same device on three content slides in a row, unless they form a declared parallel set.
- **Layout share:** in a deck of fifteen or more content slides, one `layout_type` on more than `T_layout` of them.
- **Value rows:** side-panel value rows on more than a third of content slides, or on two in a row.
- **Not flagged:** repeated chart forms.

## 5. Good vs. Bad Example
- **Bad:** Twelve chart slides, each with a bar chart and a recommendation callout box in the same corner; by slide five the audience skips the box.
- **Good:** The same twelve slides keep their bar charts where bars fit, but four carry a note on the key bar, three a callout for the action, and the rest let the title stand alone.

## 6. Related Cards
- `CONF-007` — Unusual Chart Types for Attention or Variety (ruled, `D-053`)
- `PRIN-VIS-002` — Default to the Six Familiar Workhorse Charts
- `PAT-VIS-012` — Mark the Event That Explains the Data Right on the Chart
- `PAT-DSN-001` — Choose Between One-Sided and Two-Sided Layouts Based on Visual Pairing
- `ANTI-DSN-002` — Slide-Level Decorative Noise — Repeated Logos, Filler Imagery, and Boxes With Both Fill and Outline
