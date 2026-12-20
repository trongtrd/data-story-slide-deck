---
id: PAT-VIS-016
title: Build an Estimate From Its Drivers and Show Its Range
type: pattern
stage: VIS
origin: supplementary
sources: [SRC-SEC-030]
status: accepted
revised: "2026-12-11 (D-123 accepted)"
---

# `PAT-VIS-016` — Build an Estimate From Its Drivers and Show Its Range

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.2 (estimate basis, calculation slide, sensitivity backup), for the `v0.2` batch review. `PRIN-VIS-006` covers model output from a study; this card covers our own estimates (projections, sizing, savings) computed from traced inputs. The sensitivity view starts as a driver table; a tornado chart is a later step (`D-121` §3).

## 1. Statement
When a slide shows a number the deck computes rather than reads from a source (a projection, a market size, a saving), mark it as an estimate and show how it is built:
- **Recomputable:** the estimate carries a formula over traced inputs, so a script can recompute it and a reader can open it.
- **Basis on the slide:** the inputs appear next to the number, as a short strip of number cards joined by operators or a basis line under the row that uses it.
- **One build-up slide at most in the main deck:** a calculation slide shows how the number is built from three or more inputs; one step of arithmetic (two inputs and a result) or a plain sum is not a slide. A sum or bridge reads better as a waterfall (`PAT-VIS-011`).
- **Range:** an estimate resting on three or more inputs gets a backup slide with a driver table: each driver's value, basis, low and high values, and the result at its low and at its high, ordered by how far the result moves. A sensitivity bar chart (tornado) of the same rows is a later addition.

## 2. Why It Matters
An estimate shown like a measured fact borrows a certainty it does not have. Audiences trust a number they can rebuild, and the first question about a projection is "what does it assume?". Showing the drivers and the range answers that question before it is asked, and the sensitivity view tells the decision-maker which assumption to watch, which links to the decision gates of `PAT-STR-005`.

## 3. Agent Application
- **`deck-storyline-builder` (`G2`):** list each estimate the storyline rests on with its drivers, and ask the owner to confirm each driver's value and its low-high range (multiple choice, recommended values with their basis).
- **`deck-visual-planner` (`G3`):** for each estimate, choose where its basis appears: a basis strip on the slide that uses it, a build-up slide (three or more inputs, one per main deck), or a basis line in a table row. Plan the sensitivity backup for estimates with three or more inputs.
- **`deck-builder`:** record the estimate as a derived value with a proposed `formula` over input ids (extending today's `aggregation`), `estimate: true`, its `assumptions[]`, and per driver a `range` with `low`, `high` and `basis`. Build the driver table as a look-up table (`PAT-VIS-006`) sorted by swing, with the largest swing as the one focal row (`PRIN-DSN-004`); compute the result at each driver's low and high from the formula, the other drivers held at their values.
- **`deck-reviewer` (`G4.9`):** recompute each formula and check that every estimate shown has its basis on the slide or a pointer to its build-up slide.

## 4. Testable Checks
Proposed for `validate_spec.py` after acceptance:
- **Formula recomputes:** a derived value's formula, evaluated over its inputs, equals the shown value within rounding.
- **Estimate declared:** a value marked `estimate: true` has a formula and at least one assumption.
- **Basis shown:** every estimate on a slide has a basis strip, a basis line, or a build-up slide in the deck.
- **Build-up earns its slide:** a build-up slide has at least three inputs and at least one multiplication or division; more than one in the main deck is flagged.
- **Range for multi-driver estimates:** an estimate with three or more inputs, in a deck with an appendix, has a sensitivity backup; each driver's value lies within its range, and each range has a basis.

## 5. Good vs. Bad Example
- **Bad:** "The pilot will save 1.2 billion VND a year" as a single big number with no basis; asked how, the presenter opens a spreadsheet.
- **Good:** The same number with a basis strip beneath it: "40 stores × 2.5 million VND saving per store per month × 12 months", and an appendix slide where store count, saving per store and adoption month each show a low and high value and the saving at each, with saving per store as the top, focal row.

## 6. Related Cards
- `PRIN-VIS-006` — Show Model Estimates on the Audience's Scale With Their Uncertainty
- `PRIN-AI-003` — Maintain Strict Factual Grounding and Separate Facts From Inferences
- `PAT-VIS-011` — Build Waterfall Charts So the Cascade Reads and the Zero Baseline Holds
- `PAT-VIS-006` — Use a Table When the Audience Must Look Up Values, and Design It to Scan
- `PAT-STR-005` — Audit the Decision Before the Storyline Locks
