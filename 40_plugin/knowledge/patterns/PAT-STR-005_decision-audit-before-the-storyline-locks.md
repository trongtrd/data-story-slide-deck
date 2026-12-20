---
id: PAT-STR-005
title: Audit the Decision Before the Storyline Locks
type: pattern
stage: STR
origin: supplementary
sources: [SRC-SEC-030, SRC-SWD-000, SRC-SWD-002]
status: accepted
revised: "2026-12-11 (D-123 accepted)"
---

# `PAT-STR-005` — Audit the Decision Before the Storyline Locks

> **Provenance:** proposed 2026-12-09 from `SRC-SEC-030` §2.1 (the source's decision audit), for the `v0.2` batch review. It extends `PRIN-AI-002` from challenging the draft to testing the recommendation itself. The source's thresholds are not adopted (`CONF-024`). Scope and gate placement settled in `D-121` §1-§2.

## 1. Statement
In a deck with `objective: decision`, before G2 is approved, test the recommendation the storyline will carry, with the numbers already in `inputs/`:
- **Constraints and known costs:** list every binding constraint (budget, capacity, rule, deadline) and every known cost, and recompute the headline number with them included.
- **Strongest alternative:** name the option a sceptic in the room would propose instead, and test it with the same numbers.
- **Flip point:** find the input the answer is most sensitive to and the value at which the recommendation stops being the best option.
- **Range:** state the headline as low, base and high; the titles claim no more than the base case supports.
- **Decision gates:** turn the flip point and the main risks into two to five gates, each with a metric, a threshold, a date and the response if it is crossed.

Each finding goes to the main deck, to the appendix, or is dropped with a recorded reason. Gates go to the appendix unless the owner moves them to the closing slide. A `shared_understanding` deck skips the audit.

## 2. Why It Matters
A storyline can be clear and well built and still recommend the wrong thing, because the numbers left out a constraint, a cost or a better option. Decision-makers ask these questions first, and the cheapest moment to answer them is before slides exist (G2 before G3). Gates give the audience a way to say yes now and still stop later, which is often what makes a recommendation acceptable to a sceptic.

## 3. Agent Application
- **`deck-storyline-builder` (`G2`):** run the audit on the draft storyline and present each finding as a multiple-choice question with a recommended placement (main deck, appendix, drop) and a one-line reason (`D-009`). Record the result in a proposed `decision_audit` block: `constraints[]`, `strongest_alternative`, `flip_point` (input, value, source), `range` (low, base, high), `gates[]` (metric, threshold, when, response), and `placement` per finding.
- **Use only traced inputs (`PRIN-AI-003`):** a constraint, cost or alternative that `inputs/` does not support becomes a question to the owner, never an invented number. If the flip point cannot be computed from the inputs, say so and leave it open.
- **Skeptics:** when the brief maps skeptics, the strongest alternative is the one the mapped skeptic would raise; its answer slide is a `skeptic_objection_slides[]` entry. With `resistance_assessment: none_identified`, the audit still runs, but findings go to the appendix or the speaker notes, not to defensive slides (`D-035`).
- **Gates:** by default they sit on an appendix slide; the agent offers the closing slide as the alternative. When the owner chooses it, the gates sit under the primary action as step cards (`PAT-STR-003`), not as a new list of caveats.

## 4. Testable Checks
- **Audit present:** a G2-approved storyline whose brief has `objective: decision` has a `decision_audit` block; a `shared_understanding` storyline needs none.
- **Every finding placed:** each audit finding has `placement` of `main`, `appendix` or `drop`; `drop` carries a reason.
- **Traced:** every number in the audit resolves to `inputs/` or is marked as an open question.
- **Gates complete:** each gate names a metric, a threshold, a time and a response; two to five gates when gates are used; gates on the closing slide carry `placement: main` chosen by the owner.
- **Titles within range:** no title states a value outside the audit's base case without saying it is a high or low case.

## 5. Good vs. Bad Example
- **Bad:** The storyline recommends a new night shift saving 120 million VND a month; the overtime ban that caps the saving and the cheaper option of moving one existing shift appear nowhere, and the CFO raises both in the meeting.
- **Good:** At G2 the agent asks: "The overtime cap lowers the saving to 85 million (base), 60-110 million (range); moving the 18:00 shift saves 70 million with no hiring. Recommended: keep the night shift, show the comparison on one slide, and add a gate in the appendix: if saving is below 60 million after three months, revert." The owner accepts.

## 6. Related Cards
- `PRIN-AI-002` — Challenge Assumptions Constructively and Ask Clarifying Questions Before Critiquing
- `PRIN-AI-003` — Maintain Strict Factual Grounding and Separate Facts From Inferences
- `PRIN-CTX-003` — Anchor the Presentation on a Single, Realistic Primary Action
- `PAT-STR-003` — Close on a Decision Summary Slide That Stays Up During Discussion, Not a "Thank You" Slide
- `PAT-VIS-016` — Build an Estimate From Its Drivers and Show Its Range
