---
id: PRIN-STR-003
title: Structure Content Around the Narrative Arc and Audience Tension
type: principle
stage: STR
origin: swd-core
sources: [SRC-SWD-000, SRC-SWD-003]
status: accepted
revised: 2026-12-03 (D-119; earlier 2026-10-27, D-017 re-cast)
---

# `PRIN-STR-003` — Structure Content Around the Narrative Arc and Audience Tension

## 1. Statement
Organize presentations around a **Narrative Arc** (`Plot` → `Rising Action` → `Climax` → `Falling Action` → `Resolution`, or the compact three-part **Story Mountain**: `Plot` → `Twist` → `Ending`) driven by `Narrative Tension`, the gap that matters to the `Audience` between current reality and what they need or assume. When the audience must decide, the `Climax` is the peak of urgency (human or financial impact, whichever weighs more with the decision-makers in the room). When the audience must understand findings (`shared_understanding`), the `Climax` is the principal finding: what the evidence shows, for whom or where it holds, and the question it leaves open.

## 2. Why It Matters
Without `Narrative Tension`, a presentation reads like a flat list of facts that audiences quickly forget and feel no urgency to act upon. Structuring evidence so tension rises to an undeniable peak (`Climax`)—whether that peak is human pain (new hires struggling and quitting) or financial bleed—makes maintaining the status quo uncomfortable and turns the `Primary Action` into the natural relief. In a research or assessment briefing the tension lies between what the audience expected and what the evidence shows; adding a cost or a cause the data never measured makes the peak sharper and the deck wrong.

## 3. Agent Application
- In `storyline-builder` (`Checkpoint G2`), assign every slide in `storyline.md` to an explicit narrative stage:
  1. **Plot:** Shared context, common ground, and credible scope.
  2. **Rising Action:** Accumulating empirical evidence that the current reality is failing or creating hidden risk/cost.
  3. **Climax:** The single sharpest moment of tension, chosen from `context_brief.md`:
     - `objective: decision`: the human or operational peak and the financial or strategic peak; lead with the one that hits the primary decision-maker harder and use the other as reinforcing evidence in `Falling Action`. Do not default to the biggest dollar figure.
     - `objective: shared_understanding`: `principal_finding` (the result, stated without hedging beyond what the evidence requires), `applies_to` (the population, setting or period it holds for) and `open_question` (what the evidence does not settle, such as cause, size or trend). Record a cost or cause only when an input measures it.
  4. **Falling Action:** Root-cause synthesis, quantified upside of the solution, and preemptive objection handling.
  5. **Resolution:** Explicit `Primary Action` and immediate next steps (with `shared_understanding`, what the findings mean).
- Plan explicit narrative bridges wherever the storyline shifts domains (e.g., bridging from agency spend to nurse retention).

## 4. Testable Checks
- **Explicit Arc Mapping:** Every slide in `storyline.md` is tagged with one of the 5 `Narrative Arc` stages (or 3 `Story Mountain` stages for short 3–5 slide decks).
- **Identifiable Climax:** Exactly 1–2 slides are the `Climax`. With `decision`, `climax_design` names `human_or_operational_peak` and `financial_or_strategic_peak`. With `shared_understanding`, it names `principal_finding`, `applies_to` and `open_question`; `financial_or_strategic_peak` is optional.
- **Domain Bridge Presence:** Whenever adjacent slides switch analytical domains (e.g., agency cost → HR turnover), `storyline.md` includes a transition note explaining the logical link.

## 5. Good vs. Bad Example
- **Bad (Flat Fact List):** Slide 1: Survey results. Slide 2: Roster data. Slide 3: Competency scores. Slide 4: Turnover numbers. Slide 5: Agency costs. Slide 6: Recommendations.
- **Good (Tension-Driven Narrative Arc):**
  - *Plot (Slide 1):* Every nursing unit follows one monthly rotation.
  - *Rising Action (Slide 2):* Outpatient teams that stay together see more patients.
  - *Climax (Slides 3–4):* The sharpest cost is human—new graduates lose competence and first-year turnover nearly doubles.
  - *Falling Action (Slides 5–6):* Unit-based staffing saves about $4.3M a year while weekend coverage holds steady.
  - *Resolution (Slide 7):* Approve unit-based staffing today to stop the drain.
- **Bad (research briefing):** Climax "Document requests cost applicants billions and drive them away" from a survey that measured neither cost nor attrition.
- **Good (research briefing):** Climax "Applicants struggle most when asked for additional documents"; applies to firms that used the procedure in the survey year; open question: the survey did not establish why.

## 6. Related Cards
- `PRIN-CTX-002` — Map Specific Stakeholders, Priorities, and Biases Beyond Generic Labels
- `PRIN-CTX-004` — Reframe Operational Metrics Into Audience-Specific Strategic Stakes
- `PAT-STR-001` — Withhold the Overarching Conclusion Until Rising-Action Evidence Lands
- `PAT-STR-002` — Consolidate Split Arguments to Preserve Pre-Climax Momentum
- `ANTI-STR-001` — Defaulting to Chronological Analyst Flow and Letting AI Flatten Tension
