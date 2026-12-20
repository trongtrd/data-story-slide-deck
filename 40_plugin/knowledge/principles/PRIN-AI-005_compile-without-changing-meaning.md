---
id: PRIN-AI-005
title: Carry a Finished Analysis Onto Slides Without Changing Its Meaning
type: principle
stage: AI
origin: supplementary
sources: [SRC-SEC-030, SRC-SWD-000]
status: accepted
revised: "2026-12-12 (D-123 accepted)"
---

# `PRIN-AI-005` — Carry a Finished Analysis Onto Slides Without Changing Its Meaning

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.2 (its compile mode), for the `v0.2` batch review. It gives the restyle entry point (`v0.2` item 3 in `BACKLOG.md`) its rule for fidelity.

## 1. Statement
When the user brings a finished analysis or an approved deck and asks for slides or a redesign, the job is to carry its meaning, not to improve its conclusions:
- **Inventory the decision units first:** the answer, its conditions, the claims that support it, the alternatives considered, and any gates or next steps. Mark the units the decision depends on as critical.
- **Keep the source's numbers, ranking and wording of the answer.** Shorten and restructure freely; do not change what is claimed.
- **Correct only a self-contradiction:** a change is allowed only where the source contradicts its own evidence, and each correction is logged with its location, the old value, the new value, the evidence and every slide it affects.
- **Check fidelity before rendering:** every critical unit appears on a slide with the same meaning, unit by unit.

## 2. Why It Matters
An analyst who hands over a finished piece has already made the judgments; a slide tool that quietly sharpens a hedge, drops a condition or reorders options changes the analyst's conclusion under their name. Restructuring for the audience (`PRIN-STR-003`, `PRIN-TTL-001`) is the value we add; meaning drift is the risk. A written inventory and a correction log make any change visible to the owner instead of hidden in the wording.

## 3. Agent Application
- **`deck-context-griller` (`G1`):** when the input is a finished analysis or deck, record `entry: compile` in the brief and build the decision-unit inventory (`decision_units[]`: id, kind, text, source location, critical yes or no). Ask the owner to confirm the critical units.
- **`deck-storyline-builder` (`G2`):** map every critical unit to a slide; a unit left out needs the owner's consent. Titles may be rewritten as takeaways, but a hedge ("may", "in most regions") stays in the title when the source carries it.
- **Corrections:** write each to `corrections[]` (location, old, new, evidence, affected slides) and show the list to the owner at G2; never apply one silently.
- **`deck-reviewer` (`G4`):** run the unit-by-unit fidelity check and report any unit whose number, ranking, condition or hedge differs from the source.

## 4. Testable Checks
- **Inventory exists:** a deck with `entry: compile` has `decision_units[]` with at least the answer marked critical.
- **Coverage:** every critical unit maps to at least one slide, or carries an owner-approved omission.
- **Numbers kept:** each number in a mapped unit equals the source value within rounding, unless a logged correction covers it.
- **Corrections logged:** every changed value has a `corrections[]` entry with evidence and affected slides.
- **Hedges kept:** a critical unit with uncertainty wording in the source keeps uncertainty wording on its slide (the `PRIN-VIS-006` hedge lists, EN and VI).

## 5. Good vs. Bad Example
- **Bad:** The source says "Option B is preferred in the north if the subsidy continues"; the slide title reads "Option B wins", and the condition is gone.
- **Good:** The title reads "Option B is the better choice for the north while the subsidy lasts", and the inventory shows the condition as a critical unit mapped to that slide.

## 6. Related Cards
- `PRIN-AI-003` — Maintain Strict Factual Grounding and Separate Facts From Inferences
- `PRIN-AI-004` — When Two Inputs Disagree, Keep Both Figures and Let the Owner Choose
- `ANTI-AI-002` — Allowing AI Scope Inflation to Expand Topics Instead of Narrowing Focus
- `PRIN-VIS-006` — Show Model Estimates on the Audience's Scale With Their Uncertainty
