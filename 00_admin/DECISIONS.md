# Decision Log (`00_admin/DECISIONS.md`)

This is an **append-only** log of all project, knowledge-base, and product architecture decisions (both major trade-offs and operational rules). Agents must record newly settled decisions here **inline immediately** when agreed with the user.

---

### D-001 — Adopt Stateful Grilling & Decision-Tree Interviewing (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Standard AI tools jump straight to generating slides, resulting in generic framing, flattened tension, and hallucinated audience context. We evaluated Matt Pocock's `grilling`, `grill-with-docs`, and `domain-modeling` skills.
- **Decision:** Both our project governance and our end-user presentation skills will use **decision-tree frontier interviewing** paired with **stateful file capture** (recording settled terms, decisions, and deck specs to disk immediately rather than leaving them in chat history).

### D-002 — Streamlined `00_admin/` Governance Without Overlap (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Having separate `running-notes/`, multi-file `decisions/ADR-*.md`, and overlapping status files creates confusion for incoming agents about where to read and write.
- **Decision:** `README.md` is strictly for humans. `AGENTS.md` is the single entry point for agents with a fixed linear reading order (`AGENTS.md` → `STATUS.md` → latest `handoffs/`). `00_admin/` contains only `STATUS.md` (overwritten snapshot), `ROADMAP.md`, `BACKLOG.md`, `DECISIONS.md` (single append-only file for all decisions `D-NNN`), `CONVENTIONS.md`, and `handoffs/`. No `running-notes/` folder and no separate multi-file ADR directory.

### D-003 — SWD as Primary Source, Original Synthesis, and Conflict Protocol (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** We want to publish the final plugin publicly on GitHub without copyright infringement while grounding the system in *storytelling with data* (SWD) and cross-checking with other frameworks (e.g., Minto, Duarte, Tufte).
- **Decision:** Raw sources live in `10_sources/raw/` (gitignored, local-only). All notes (`10_sources/notes/`) and knowledge cards (`20_knowledge/`) must be written in our own words with source ID citations. SWD is the `primary` tier; other sources are `secondary`. When a secondary source conflicts with SWD, agents log the analysis in `20_knowledge/CONFLICTS.md` (`open` → `ruled`) and record the user's final ruling in `DECISIONS.md`.

### D-004 — Batch Approval Gate for Supplementary Non-SWD Knowledge (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Secondary sources will contribute useful concepts that SWD does not cover in depth (e.g., SCQA, non-data concept diagrams), but auto-merging them could dilute the SWD core.
- **Decision:** Non-conflicting additions from secondary sources are tagged `origin: supplementary` with `status: proposed` and presented to the user for batch review before becoming `accepted`.

### D-005 — Stage-Batch Approval Gate for Core SWD Knowledge Cards (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Even for primary SWD concepts, the user wants to verify how principles are phrased and operationalized before they are baked into skills.
- **Decision:** All SWD-derived cards start at `status: draft` and are reviewed by the user in batches by pipeline stage (`CTX`, `STR`, `TTL`, `VIS`, `DSN`, `AI`, `REV`, `PRS`). Only `accepted` cards may be used to author `40_plugin/skills/`.

### D-006 — Language Policy for Repository vs. Chat (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** The plugin will be open-sourced on GitHub and used across English-optimized LLMs, while the user prefers conversing in Vietnamese.
- **Decision:** All repository files (governance docs, source notes, knowledge cards, schemas, skills, code) are written in **English**. Direct conversation with the user happens in **Vietnamese**.

### D-007 — Single Canonical `GLOSSARY.md` in `20_knowledge/` (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Splitting glossaries across root and subfolders risks drift, while mixing domain terms with implementation details bloats definitions.
- **Decision:** Maintain a single `20_knowledge/GLOSSARY.md` divided into two sections: **Storytelling Terms** (shipped with the plugin) and **System Terms** (pipeline & architecture vocabulary). Update inline immediately when terms settle, using tight 1–2 sentence definitions plus `_Avoid:_` lists.

### D-008 — Dual Output Formats (`.pptx` Primary, `.html` Secondary) via Shared Slide Spec (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** PowerPoint (`.pptx`) with native editable charts is essential for human last-mile tweaking, while HTML decks excel at rich animations and web delivery.
- **Decision:** Upstream stages (`Context → Story → Visual Plan → Review`) are format-agnostic and produce a unified intermediate `slide_spec.yaml`. At Checkpoint G1, the user selects the target format (`pptx` default, or `html`). We build the native editable `.pptx` renderer first in MVP, and add the `.html` renderer afterward without changing upstream skills.

### D-009 — End-User Interview Protocol: Rounds of Up to 4 Frontier Questions With Recommendations (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Asking 15 questions at once overwhelms slide creators; asking 1 question at a time takes too many turns for busy professionals.
- **Decision:** Presentation skills interview the user in rounds of **at most 4 unblocked frontier questions**. Every question must include a concrete **recommended answer** inferred from the input report so the user can reply "yes" to accept. Agents never ask the user for facts already present in the uploaded documents/data.

### D-010 — Four Stateful Pipeline Checkpoints (G1, G2, G3, G4) (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Fully autonomous slide generation fails on audience nuance, while stopping after every micro-step is tedious.
- **Decision:** The deck pipeline enforces four stateful checkpoints saved to the user's deck workspace:
  - **G1 Context Brief (Mandatory):** Audience, single desired action, stakes, Big Idea sentence, delivery mode (live vs. standalone), target format (PPTX/HTML), deck language, and brand/theme.
  - **G2 Storyline & Takeaway Titles (Mandatory):** Narrative arc (plot, rising action, climax, falling action, resolution) and ordered slide takeaway titles passing horizontal logic.
  - **G3 Visual & Layout Plan (Lightweight Table Approval):** Proposed chart/diagram type, trade-offs (what it shows vs. obscures), and layout per slide.
  - **G4 Adversarial Draft Review (Mandatory):** Critique against SWD checklists, claim-vs-evidence check, and rendered slide images before final export.

### D-011 — Multilingual Output Decks With Tiered Language Rules (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Output decks may be requested in English, Vietnamese, Chinese, Spanish, Portuguese, Japanese, or Korean. However, typography, word/character limits for takeaway titles, and number formatting vary significantly across scripts.
- **Decision:** The pipeline accepts any of the 7 target languages (selected at G1, defaulting to the input report's language). For specialized typographic and title-length linting rules (`20_knowledge/language-rules/`), we officially author and validate **English (`LANG-EN`) and Vietnamese (`LANG-VI`) first** in MVP, then expand to CJK (`ZH`, `JA`, `KO`) and Romance (`ES`, `PT`) rule cards in later iterations.

### D-012 — MVP Input Scope: Reports + Tabular Data First, Deck Makeover Later (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Supporting both greenfield report-to-deck generation and existing `.pptx` makeover from day one doubles parser complexity.
- **Decision:** MVP targets greenfield deck creation from documents (`PDF`, `DOCX`, `MD`, `TXT`) plus optional tabular datasets (`CSV`, `XLSX`). Existing `.pptx` makeover ("before & after" redesign) is deferred to a post-MVP phase, but `slide_spec.yaml` will be designed to support both workflows.

### D-013 — Target Agent Platforms & Cross-Platform Strategy (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** We want the skill suite to work in Gemini Antigravity, Claude Code, and OpenAI Codex/ChatGPT.
- **Decision:** Author platform-neutral skills in `40_plugin/skills/` using the standard `SKILL.md` format. Use **Gemini Antigravity** and **Claude Code** as primary development/testing environments during P4–P5, run cross-platform evaluation on **Codex** in P6, and add platform-specific packaging manifests in P7.

### D-014 — Consolidated 7-Folder Repository Layout & Local Git Workflow (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Separating `40_skills`, `50_tooling`, and `60_plugins` caused unnecessary duplication since a distributable plugin contains both skills and scripts. Also, working inside Dropbox requires care with Git.
- **Decision:** Use the 7-folder layout (`00_admin`, `10_sources`, `20_knowledge`, `30_design`, `40_plugin`, `50_evals`, `90_archive`). Real user presentations are created outside this repo. Initialize a local Git repository immediately (single-machine use while in Dropbox; clone outside Dropbox when publishing to GitHub). Capture decisions/glossary inline during sessions, and write a handoff + update `STATUS.md` at session wrap-up whenever files or decisions change.

### D-015 — Unified `deck-` Prefix Naming Convention Across All Six Pipeline Skills (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Having mixed prefixes (`deck-orchestrator`, `context-griller`, `storyline-builder`, `visual-planner`, `deck-builder`, `deck-reviewer`) makes skill names harder to remember and prevents IDE chat autocomplete from grouping the entire skill suite under a single typed prefix.
- **Decision:** Standardize all 6 skills in `40_plugin/skills/` with the `deck-` prefix while preserving descriptive role suffixes: `deck-orchestrator`, `deck-context-griller`, `deck-storyline-builder`, `deck-visual-planner`, `deck-builder`, and `deck-reviewer`. Typing `deck-` in any supported coding tool surfaces the complete suite, and the `deck-` namespace remains brand-neutral for open-source distribution.

### D-016 — Dual Licensing: Apache-2.0 for Code, CC BY 4.0 for Content (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** The public release mixes executable tooling (`40_plugin/scripts/`, `50_evals/scripts/`) with written knowledge (`20_knowledge/`, skills, docs). A single code license fits prose poorly, and a copyleft license would discourage corporate adoption.
- **Decision:** Release code under **Apache-2.0** and knowledge cards, skills prose, and documentation under **CC BY 4.0**, with a `NOTICE`/attribution file crediting SWD authors and a trademark/non-endorsement disclaimer (P7.2).

### D-017 — Re-cast SWD-Derived Case Studies With Original Scenarios Before Release (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** `EX-001`..`EX-004` and all four benchmark runs recreate SWD's published fictional case studies (persona names, product names, scenarios). Text overlap is low, but reusing another author's creative examples is the largest remaining copyright risk.
- **Decision:** Before public release (P7.2), rewrite the worked examples and benchmarks with original scenarios, names, and self-generated data while preserving the SWD lessons they teach. P7.0 tooling fixes do not invest in beautifying the current scenarios.

### D-018 — Public Repository Scope Excludes Source Notes and Session Handoffs (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** `10_sources/notes/` are close per-article summaries (1,000–1,500 words each) that could be read as derivative works; `00_admin/handoffs/` contain internal session logs and machine paths of little value to end users.
- **Decision:** The public release excludes `10_sources/notes/` (keep `SOURCES.md` citations only) and moves handoffs out of the published tree (archive or omit). Governance files (`AGENTS.md`, `00_admin/` core files) remain public.

### D-019 — Insert Phase P7.0 (Remediation) Before Packaging (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** An independent audit found that the 100/100 eval scores measured format conformance (injected wrong data still passed), that the shipped `.pptx` differed from the Pillow PNGs used for G4 QA, and that P1–P6 were uncommitted. Packaging first would ship these defects.
- **Decision:** Run **P7.0** first: commit P1–P6, fix the `.pptx` renderer, produce QA renders from the real `.pptx`, harden `validate_spec.py` and the eval suite (negative tests, staleness, self-attested vs. machine-verified checks). Then proceed P7.1 → P7.2 → P7.3.

### D-020 — Authoritative G4 Visual QA Renders Come From the Compiled `.pptx` (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** The Pillow PNG exporter is a separate re-implementation of the layout, so it drifted from the actual PowerPoint deliverable and hid real defects from `deck-reviewer`.
- **Decision:** `renders/slide_*.png` for `pptx` decks are produced by converting the compiled `.pptx` through headless LibreOffice and rasterizing the PDF (`pypdfium2`), with a `renders/render_manifest.json` recording source hashes. The Pillow exporter remains only as a labeled `pillow_preview` fallback and is not accepted as G4 evidence for `pptx` decks.

### D-021 — Machine-Verifiable Gate Approvals via Content Hash Stamps (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Gate artifacts could be advanced by an agent writing `status: approved` itself, and edits after approval went undetected.
- **Decision:** When the user approves G1/G2/G3, the skill runs `validate_spec.py --stamp-approval` to write an `approval` block (`approved_by`, `approved_at`, `content_sha256`). The validator fails an approved artifact whose stamp is missing or whose content hash no longer matches. Self-attested `*_verified` flags are reported separately from machine-verified checks.

### D-022 — Self-Contained Plugin With Synced Copies and Root-Level Packaging Folders (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** An installed plugin cannot reach `20_knowledge/` or `30_design/`, but moving canonical files into `40_plugin/` would break the file responsibilities in `AGENTS.md`. Agent platforms also expect manifests in fixed places.
- **Decision:** Canonical files stay where they are. `50_evals/scripts/sync_plugin_resources.py` copies contracts, `workflow.md`, `GLOSSARY.md`, `INDEX.md`, and accepted cards byte-for-byte into `40_plugin/contracts/` and `40_plugin/knowledge/` (never edit the copies; the eval suite fails on drift). `40_plugin/` carries `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `install.py`, `requirements.txt`, and `examples/quickstart/`. New top-level packaging folders are approved: `.claude-plugin/` (Claude Code marketplace, also read by Codex), `.agents/plugins/` (Codex marketplace), and `.github/` (CI). Skills reference resources only through `${CLAUDE_PLUGIN_ROOT}` and run commands through `scripts/deckctl.py`.

### D-023 — Private Runtime Environment Outside the Plugin and Dropbox (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** Plugin directories are replaced on update and the repository's Dropbox-synced `.venv/` broke across machines; agents also start scripts with whatever `python` is on PATH.
- **Decision:** `install.py` creates a private virtual environment at `$PRESENTATION_AI_HOME/venv` (default `~/.presentation-ai/venv`) and a stable plugin copy at `$PRESENTATION_AI_HOME/plugin` for Codex/Antigravity skills. `deckctl.py` re-runs itself with that environment's Python when packages are missing. LibreOffice remains a user-installed prerequisite reported by `deckctl.py doctor`.

### D-024 — Scenario Re-Casting Is an Editorial Change That Keeps Cards Accepted (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** `D-017` requires replacing SWD-derived scenarios (personas, products, settings) across 18 accepted cards, the contracts, and the skills. Sending all of them back to `draft` would block the skill suite for a change that leaves every rule, check, and agent instruction intact.
- **Decision:** Replacing names, numbers, and settings inside a card's examples (including the worked-example cards `EX-001`..`EX-004`) without changing its Statement, Agent Application, or Testable Checks is editorial. The card stays `accepted`, gains `revised: 2026-10-27 (D-017 re-cast)` in its frontmatter, and is listed in the session handoff for the user's spot-check. Any change to a rule, threshold, or check still requires the normal `draft` → `accepted` review (`D-005`).

### D-025 — Adopt the Hiroshima Slide Primer as a Secondary Source, Rule by Rule (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** `SRC-SEC-005` (a CC BY-SA student primer) covers basics our SWD sources leave out, such as a zero baseline for bars and text legibility, but it targets live academic talks rather than data decks that are often read standalone.
- **Decision:** Register it as a secondary source and draft only the rules that survive evaluation as `proposed` cards (`PRIN-VIS-004`, `PRIN-DSN-005`, `PAT-STR-003`, `ANTI-DSN-002`), restated in our own words with no copied text or figures. The owner rejected its universal 28 pt minimum: legibility floors must depend on text role and `delivery_mode`, and the exact thresholds are set when `PRIN-DSN-005` is reviewed. Rules that conflict with SWD go to `CONFLICTS.md`; tables and small units are deferred.

### D-026 — Legibility Floors and Rulings on CONF-001 and CONF-002 (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** `D-025` left the `PRIN-DSN-005` thresholds and two conflicts with `SRC-SEC-005` open. Higher live floors read better in large rooms but crowd small-multiples slides; standalone floors could stay at the renderer's current sizes or rise slightly.
- **Decision:** Minimum font sizes (takeaway title / chart title and callouts / labels and axes / source footnote) are 20/10/9/8 pt for `standalone` and 24/16/12/10 pt for `live` and `hybrid` decks. `CONF-001`: keep SWD; data slides always carry a takeaway title. `CONF-002`: keep the pie (>2 slices) and radar ban; keep only the slice-ordering advice for the two-slice exception.

### D-027 — Accept the Four `SRC-SEC-005` Cards; Enforcement Follows Separately (2026-10-27)
- **Status:** Accepted
- **Context & Trade-off:** The owner reviewed `PRIN-VIS-004`, `PRIN-DSN-005`, `PAT-STR-003`, and `ANTI-DSN-002`. The eval lint requires every accepted card to be bound in a skill, but the validator and renderer do not yet enforce these rules.
- **Decision:** All four cards move to `accepted` and are bound into `deck-storyline-builder`, `deck-visual-planner`, `deck-builder`, and `deck-reviewer`, folded into the existing `G4.4`, `G4.7`, and `G4.10` checks rather than new gate IDs. Validator checks, renderer changes (`live` font sizes, fill-only cards), and a benchmark rebuild are tracked in `BACKLOG.md` as the next step.

### D-028 — Colour Rules From `SRC-SEC-006`: Option A Contrast Floors and Palette-Lint Thresholds (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:**
  - The Datawrapper colour series (`SRC-SEC-006`) exposed gaps the SWD cards leave open: colour-scale choice, deck-wide colour consistency, colour-vision checks beyond red/green, and contrast for de-emphasised marks.
  - WCAG's 3:1 for every mark would flatten SWD's quiet context (`CONF-004`).
- **Decision:**
  - **Cards:** accept `PAT-DSN-004`, `PRIN-VIS-005`, `PRIN-DSN-006`, and `PRIN-DSN-007`.
  - **Contrast floors (option A):**
    - focal marks ≥ 3:1;
    - context grey ≥ 2.4:1 standalone and ≥ 3.0:1 live/hybrid;
    - tier-2 tint ≥ 1.6:1 standalone and ≥ 2.0:1 live/hybrid.
  - **Palette lint:** worst-case OKLab ΔE over normal vision and protan/deutan/tritan simulation (error < 0.08, warning < 0.12); greyscale lightness difference warning < 0.05. It replaces the hue-name red-green check.
  - **Reference colours:** these pass the floors on white and on shaded panels (`#F3F4F6`), and every pair keeps ΔE ≥ 0.12:
    - standalone: grey `#9E9E9E`, orange tint `#FBB070`, blue tint `#9FC4EE`;
    - live/hybrid: grey `#8C8C8C`, orange tint `#F0974A`, blue tint `#86B0DA`.

### D-029 — Text and Font Rules From `SRC-SEC-007`: Type Levels, Emphasis Budget, Typeface Fitness, No Rotated Text (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:**
  - The Datawrapper text and font articles (`SRC-SEC-007`) mostly confirm existing cards. They expose three gaps, each with evidence from the benchmarks:
    - the `standalone` type scale puts 8–10 sizes on a slide, several 0.5 pt apart;
    - 40 % of annotation words are bold, and callout headers are set in ALL CAPS;
    - category labels are rotated −45° when they collide.
  - Brand faces are not checked for Vietnamese glyphs, figure style, weight, or width.
  - A background-colour text halo would help text sitting on marks, but `PRIN-DSN-005` bans text outlines.
- **Decision:**
  - **Cards:** accept `PRIN-DSN-008`, `PRIN-DSN-009`, and `PAT-DSN-005`, with the thresholds in the cards:
    - ≤ 5 distinct font sizes per slide, with neighbouring sizes ≥ 1.5 pt apart;
    - one bold phrase per annotation, callout, or step paragraph: ≤ 5 words (EN) or ≤ 7 syllables (VI), and ≤ 50 % of the block;
    - ALL CAPS only for labels of ≤ 4 words, letter-spaced;
    - no centred text over 10 words;
    - no rotated text.
  - **Vietnamese headers:** no ALL CAPS in `vi` decks; card headers use bold sentence case. English headers may stay in capitals if ≤ 4 words and letter-spaced.
  - **Title face:** add an optional `deck_meta.typography.title_font_family`. A serif or display brand face may be used for the takeaway title only; labels and body use `font_family` (default Arial).
  - **Halo:** keep the `PRIN-DSN-005` ban on text outlines; the renderer keeps avoiding text-on-mark overlaps instead.

### D-030 — Universal Scope Notice and Five Tested Colour Kits (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:**
  - The plugin is built for universal compatibility: native PowerPoint charts, system fonts, and LibreOffice QA.
  - Free theme or font galleries would conflict with the grey-plus-one-accent rules (`PRIN-DSN-004`, `ANTI-DSN-001`).
  - Custom fonts do not travel with a `.pptx`.
  - Users without a brand still need a better choice than "orange or blue", and the teal example in `deck-builder` failed `PRIN-DSN-006` against the live grey.
- **Decision:**
  - **Scope notice:** the orchestrator's first message, `G1` Q4, and the plugin README state what the plugin does and does not do. Colour and font fine-tuning is the user's job; the notice gives two short tips (tie colour to data, message, or brand; install any non-default font on every presenting computer, with full Vietnamese diacritics for `vi` decks).
  - **Colour kits:** five kits defined in `30_design/contracts/colour_kits.yaml`, with English names: Orange (default), Blue, Plum, Amber, and Indigo. Each kit has a focal colour, a tier-2 tint per delivery mode, and a comparison accent. All five pass `D-028` in both modes, including worst-case ΔE ≥ 0.12 under protan, deutan, and tritan simulation. `deck_meta.colour_kit` records the kit, or `brand` for mapped brand colours.
  - **User-supplied colours:** they go through the same lint, and errors stay errors. The agent proposes the nearest passing colour; the user can still recolour the editable deck after delivery.
  - **Teal:** the teal example is removed from `deck-builder` and replaced by a reference to the kits.

### D-031 — Two P7 Milestones, PPTX-First Acceptance, and a Representative Vietnamese Pilot (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:** The owner accepted all three planning recommendations after onboarding verification at `6e5bfd1`; technical checks alone do not establish real workflow or platform readiness.
- **Decision:** Sequence P7 into milestone A (independently reviewed internal build with a successful real-document pilot) and milestone B (platform verification and public-release readiness); findings from A determine remediation before B.
- **Output scope:** PPTX is the primary acceptance target. HTML must retain correct data and readable content, but may remain a secondary/experimental output with explicit QA and typography limitations.
- **Pilot:** Start with a representative Vietnamese report and source data, targeting approximately 6–10 slides and real G1–G4 approvals; stress cases follow once the workflow is stable. Review is read-only first, with findings reported before fixes.

### D-032 — Real-report Pilot G1 Scope and Delivery Approval (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner explicitly accepted all four G1 recommendations: the briefing audience and roles, one shared diagnostic interpretation as the objective without a new policy ask, the proposed costs/demand/investment-caution Big Idea, and 8–10 Vietnamese slides for approximately ten minutes of hybrid delivery.
- **Delivery:** Editable PPTX, VCCI navy styling and portable Arial. Source material and detailed pilot artifacts remain in the private external workspace. This approval does not approve G2–G4.

### D-033 — Real-report Pilot G2 Storyline Approval (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner explicitly approved the eight-slide G2 storyline (seven main slides and one reference appendix) and authorized G3 visual planning. Keep the approved titles, order, claims, and evidence unchanged during G3.
- **Boundary:** This is not approval to build before the G3 visual-plan checkpoint; detailed private evidence remains outside the repository.

### D-034 — Real-report Pilot G3 Approval and Build Authorization (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner approved the proposed G3 visual table and authorized building the editable PowerPoint and performing G4 checks. Preserve approved narrative and selected layouts; final human G4 acceptance remains separate.

### D-035 — Editorial Remediation E1–E10 After the Real Pilot (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:** The owner did not accept the pilot at G4 (mixed title weight, highlighted caveats, defensive appendix). Tracing showed shared-layer causes, confirmed in the delivered PPTX. The owner approved proposal Q1–Q6 in `50_evals/reports/2026-10-28_p7-a4-editorial-remediation-proposal.md` in chat ("Duyệt Q1–Q6").
- **Decision:**
  - **Q1 Title weight (E1, E6):** a Color Tie span changes colour only and inherits its block's weight; `ColorTieSpan.bold` becomes optional. `bold: false` inside a takeaway title is an error unless `takeaway_title.mixed_weight_reason` is set. PPTX, HTML and previews use the same weights (700/400).
  - **Q2 Reading note (E2):** job 7 gains an optional `reading_note`: one short sentence rendered as `Note:` / `Lưu ý:` directly above the source line, in footnote size and colour, never a card; at most 25 words (EN) / 35 syllables (VI). A limitation that changes the interpretation stays visible in the title, chart title or an annotation. Note-like callouts and annotations get a warning, not an automatic rewrite.
  - **Q3 Audience-led appendix and neutral tone (E3, E7):** skeptics are mapped only when they exist; `audience_map.resistance_assessment: none_identified` (with a reason) is a valid G1 answer and skeptics are never invented. Objection slides apply only to mapped skeptics. Appendix beats and slides need an `audience_need`; "someone might ask" goes to speaker notes or the review report. G4.12 becomes "anticipated questions" answered outside the slides. Add a Vietnamese briefing benchmark with no skeptic.
  - **Q4 Editorial G4 (E4, E5):** the G4 record separates machine checks, agent review and human decision; only explicit owner words set `human_g4: accepted`. New checks G4.13 prominence matches importance, G4.14 audience relevance, G4.15 neutral tone. Reports never sum layers into one score. `recommendation_callout.kind: action | implication` (default `action`); `implication` uses a neutral label and annotation styling.
  - **Q5 Deck-level findings (E8–E10):** a caveat that negates or narrows the title means the title is fixed; the focal tier goes on the bars that prove the title; each distinctly coloured entity named in a title is tied within the emphasis budget. When the objective is shared understanding, the closing slide states the conclusion and the meeting step goes to notes. Speaker notes are a presenter script in the deck language, free of file references, cell references and unformatted numbers; the internal-vocabulary check covers notes.
  - **Q6:** `90_archive/` is gitignored; private pilot material is never staged or copied into tracked files.
- **Boundary:** Old specs stay valid where possible (`g4_review_audit.status` kept as a deprecated alias). The pilot revision must go back through G2 (appendix and closing change) and G3 before a human G4.

### D-036 — Real-report Pilot v2 G1–G3 Re-approval Under D-035 (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner approved the v2 G1, G2 and G3 drafts in chat ("Duyệt G1–G3 v2"): no invented skeptic (`resistance_assessment: none_identified`) and a conclusion-style Big Idea (G1); new titles for slides 1, 4, 5 and 7 and removal of the methods appendix, giving seven slides (G2); reading notes instead of caveat cards, focal tier on the proving bar, a plain composition annotation on slide 6 and a conclusion close (G3). Build and agent G4 review are authorized.
- **Boundary:** Supersedes D-033/D-034 for the pilot's narrative and visual plan only; D-032 scope, audience, delivery and brand stand. Human G4 acceptance remains separate. Pilot material stays in the private workspace.

### D-037 — Real-report Pilot v2 Human G4 Acceptance (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner accepted the seven-slide pilot v2 at G4 in chat ("Duyệt G4"), keeping the slide 6 composition note on the slide. Recorded in the private spec as `human_g4: accepted` with the owner's words (D-035 three-layer record).
- **Boundary:** Acceptance covers the editable PPTX reviewed in the private workspace; HTML stays secondary without browser QA, and PowerPoint editing/projection on the target device remains untested (milestone B). This closes the real-pilot part of milestone A; other P7-A4 findings stay open.

### D-038 — Milestone A Remediation: Render-Attestation Lifecycle and Real-Application Fixes (2026-10-28)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked to carry out the milestone A assessment and move to milestone B ("Do it"). The pilot's first-render cycle forced agents to self-attest render inspection before any render existed; real-PowerPoint and browser checks exposed differences that LibreOffice QA renders cannot show.
- **Decision:**
  - `rendered_png_qa.zero_text_overlap_or_clipping` and `compound_word_linebreak_safe` may be `false` while `g4_review_audit.status` is pending; the validator requires `true` once the agent review is complete.
  - Percentage-point axes quote only an unquoted `%`; statement slides place short content one third down the free space.
  - PPTX data labels carry formatting on each run and an explicit `c15:layout` size; connectors drop the theme style. HTML cards use fill only, size to content, and statement heroes follow `kind`.
  - Real-application checks (PowerPoint via COM on copies, browser pane for HTML) are recorded as milestone B evidence, separate from LibreOffice QA renders.
- **Boundary:** The G4-accepted pilot deck is not re-rendered without the owner's go-ahead. Open minor items (rotated y-axis titles, threshold label placement, HTML typography) stay in BACKLOG. Assessment: `50_evals/reports/2026-10-28_p7-a4-milestone-a-assessment.md`.

### D-039 — Milestone A Closed (2026-10-28)
- **Status:** Accepted
- **Decision:** The owner closed P7 milestone A in chat ("Đóng A và commit") on the evidence in `50_evals/reports/2026-10-28_p7-a4-milestone-a-assessment.md`: independent review and remediation done, real pilot accepted at G4 and re-rendered with the PowerPoint fixes, no unresolved critical pilot defect. Work moves to milestone B; open minor items B-6..B-8 stay in BACKLOG.

### D-040 — Antigravity Test Remediation P1–P8 (2026-10-29)
- **Status:** Accepted
- **Context & Trade-off:** The Antigravity run on ANU Poll 58 passed every machine check yet scored 9/20 against the owner's submission: dropped null result, reversed conclusion, no uncertainty, causal wording, invented ask; PowerPoint also lost negative-bar colours (B-9). The owner approved all eight proposals in chat ("Approve P1–P8").
- **Decision:** Implement P1–P8 of `50_evals/reports/2026-10-29_p7-b1-antigravity-anupoll58-evaluation.md`: P1 `invertIfNegative` off on bars plus QA; P2 G2 digest scoped to G2 sections (old whole-file digest still accepted), G3 leaves `slide_spec.yaml` to the builder, `inputs/` prefix tolerated, `pending` allowed for G4.10 while pending, source-input existence checked; P3 unknown spec keys warned; P4 optional `ci_low`/`ci_high`/`significant` on data points, a `dot_whisker_chart` family and error bars, with a new supplementary card that stays `proposed` until batch review; P5 `study_design` and `population` in the brief, causal-verb lint for observational designs, estimand/unit/comparison fields and a reviewer source re-read (CHK-REV-002, LANG-EN, LANG-VI revised under this approval); P6 G2 evidence ledger including null results; P7 `action_contract.objective: decision | shared_understanding`; P8 gate "claims to check" digest and stage-skill paths in the orchestrator.
- **Boundary:** New fields are optional and new checks start as warnings unless stated; existing benchmarks and the accepted pilot must stay valid. Validator rules that rely on the new uncertainty card apply as warnings until that card is accepted.

### D-041 — PRIN-VIS-006 Accepted; CONF-005 Ruled (2026-10-29)
- **Status:** Accepted
- **Context & Trade-off:** `D-040` added a proposed card on model estimates and uncertainty, logged against SWD's decluttering as `CONF-005`. Options were always requiring intervals, leaving them optional, or a default with a recorded exception; and accepting the card on project evidence now or waiting for a published source.
- **Decision:** The owner accepted `PRIN-VIS-006` as written and ruled `CONF-005`: show 95% intervals on `model_estimate` panels by default as thin muted whiskers; omit them only with `uncertainty_omitted_reason` (non-technical audience, every shown estimate clearly significant). Uncertainty checks stay warnings; the two interval errors stay errors. The card rests on project evidence (`D-040`); a published source (candidate `SRC-SEC-004`) is to be distilled and added later.

### D-042 — No AI Attribution; Local History Rewritten (2026-10-29)
- **Status:** Accepted
- **Context & Trade-off:** The owner does not want Claude or Anthropic credited anywhere ("Commit + clean history"). 14 of 15 local commits carried a `Co-Authored-By` trailer, and three reports named the tool as author. Rewriting history changes every commit hash after the root, so hash references in immutable handoffs and earlier decisions go stale.
- **Decision:** No commit, PR or repository file credits an AI tool or vendor; reports say "Prepared at the owner's request". The unpushed local history was rewritten with the trailer removed (trees unchanged; a pre-rewrite bundle was kept outside the repo). Handoff `tool:`/`model:` fields remain as session metadata. Old → new hashes, for references in handoffs, earlier decisions and the external test kit (`plugin_source` frozen at old `54d255d`):

  | Old | New |
  |---|---|
  | `679913c` | `190c285` |
  | `71f2d0d` | `9722a6f` |
  | `54d255d` | `09ca3c3` |
  | `7d09e54` | `bf3ada3` |
  | `dc24790` | `d4c5174` |
  | `540fc89` | `22d7134` |
  | `6e5bfd1` | `09e6532` |
  | `b7a3638` | `5f13a62` |
  | `f89eaa8` | `93db292` |
  | `27ecc0b` | `d0e4e22` |
  | `a20f212` | `9853eec` |
  | `d047a78` | `3876f7a` |
  | `8dd65da` | `f15e28d` |
  | `e5a7d1f` | `c891b80` |


### D-043 — ANU Poll 58 Run 2 Remediation Q1–Q5 (2026-10-29)
- **Status:** Accepted
- **Context & Trade-off:** Run 2 with the `D-040` plugin scored 11/20 (run 1: 9/20). The targeted fixes held, but a title quantity contradicting its own chart ("two-fifths" vs 28.6%) passed the validator, the reviewer's source re-read and G4; the evidence ledger was selective; intervals were omitted with boilerplate reasons; one panel mixed units. The owner approved all five proposals in chat ("Duyệt Q1–Q5").
- **Decision:** Implement Q1–Q5 of `50_evals/reports/2026-10-29_p7-b1-antigravity-anupoll58-run2-evaluation.md`: Q1 title/annotation/callout quantity check against the slide's plotted values and a `title_quantity` field in the reviewer's source re-read; Q2 ledger entries required for plotted model estimates when a ledger exists, and an appendix required when the storyline moves items to it; Q3 warning when `uncertainty_omitted_reason` is set but the cited source row carries interval bounds, optional `unit_kind` on data points with a mixed-unit panel warning, and a visual-planner step to prefer marginal effects or predicted probabilities when the inputs have them (`PRIN-VIS-006` wording revised under this approval); Q4 `LANG-EN`/`LANG-VI` lint additions and a `title_quantity` field in `CHK-REV-002` G4.8 (both revised under this approval) (motivate, effect in panel titles, oppose/resist for reference-group coefficients, prescriptive modals under `shared_understanding`); Q5 B-10 label room, dot-whisker axis title and near-zero labels, quickstart spec updated.
- **Boundary:** New checks are warnings; existing benchmarks and the accepted pilot must stay valid. New fields are optional.

### D-044 — QA Renders From PowerPoint First; LibreOffice Optional (2026-10-29)
- **Status:** Accepted (amends `D-020`)
- **Context & Trade-off:** `D-020` required LibreOffice to render G4 QA images from the compiled `.pptx`. The owner judged a ~350 MB office suite a likely reason for users to reject the plugin; most target users already have Microsoft PowerPoint, whose own export is also more faithful to what the audience sees (run 2: LibreOffice hid B-10 and showed an axis-title overlap PowerPoint does not have). The owner approved the fallback order in chat ("hãy thực hiện phương án này").
- **Decision:** QA renders still come from the compiled `.pptx` (`D-020` intent kept), through the first available renderer: (1) Microsoft PowerPoint (Windows via COM, macOS via AppleScript; hidden, read-only, closing only the presentation it opened and quitting only an instance it started), (2) LibreOffice, (3) none: the deck is still built, `renders/` holds Pillow previews labelled `pillow_preview`, and the agent tells the user these are not G4 evidence and asks them to open `output/presentation.pptx` for the visual check. `render_manifest.json` records `render_source` (`pptx_powerpoint` | `pptx_libreoffice` | `pillow_preview`). `PRESENTATION_AI_RENDERER=powerpoint|libreoffice|none` forces a choice; benchmarks pin LibreOffice so CI on three OSes stays comparable. `doctor` reports a missing renderer as a warning, not a failure.
- **Boundary:** The macOS PowerPoint path is unverified until tested on a Mac (milestone B). Pillow previews never satisfy G4.10 on their own.

### D-045 — Skill Diet of the Six Deck Skills, Targeted Eval (2026-10-29)
- **Status:** Accepted
- **Context & Trade-off:** The six `SKILL.md` files total about 103 KB; a stage loads the orchestrator plus its stage skill (up to ~37 KB) and every session loads all six descriptions. A skill-diet measure-only pass (`50_evals/reports/2026-10-29_p7-skill-diet-plan.md`) found the card tables (28 KB) restating rules that the steps state again, a repeated plugin-root block, and motivation text. A full skill-diet eval would cost 540–810 agent sessions. The owner approved the plan and eval option B in chat ("Duyệt (Recommended)", "B. Có trọng tâm (Recommended)").
- **Decision:** Slim the six skills per the plan's §2 (target ~71 KB), one skill at a time, everything kept in `SKILL.md` (no `references/`, since `install.py` copies only `SKILL.md` and the lint scans only `SKILL.md`). Keep every card ID, gate stop, approval rule, stamp command, warning-only rule and the platform skill-loading note. Verify with the project suite after each skill, a rule inventory of before vs after, and a before/after behaviour eval for `deck-builder` and `deck-reviewer` only.
- **Boundary:** No accepted card or contract changes. A rule the inventory or eval shows was lost goes back in.

### D-046 — ANU Poll 58 Run 3 Remediation Z1–Z6 (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** Run 3 (slimmed skills `D-045`, ZCode + GLM-5.3-Flash) scored 15/20 (runs 1–2: 9 and 11). Every plotted number traced to its source, but slide 9 claimed party divides "only" owners and mortgagors on the strength of a p = 0.067 renter gap, using a different Stata estimand from slide 8 for the same contrast; slide 8's title stated a claim its chart did not plot. The renderer drew horizontal-bar thresholds on the category axis, put end labels on CI whiskers, ignored role-based point colours and dropped category labels silently; the validator split frontmatter on any `---`. The owner approved all six proposals in chat ("Duyệt Z1–Z6").
- **Decision:** Implement Z1–Z6 of `50_evals/reports/2026-10-30_p7-b1-zcode-anupoll58-run3-evaluation.md`: Z1 optional `estimand` on data points, a cross-slide estimand warning, and an absence-claim warning when an excluded estimate is borderline (contract `slide_spec.schema.yaml` revised under this approval); Z2 title clauses with no plotted evidence and superlatives with overlapping intervals warn; Z3 renderer fixes (value-axis thresholds on horizontal bars, end labels clear of whiskers, role-based point colours, label-drop warning, word-boundary axis-title wrapping) and warnings for unlabelled multi-series panels and whiskers on stacked complements; Z4 strict frontmatter delimiters; Z5 methods content for methods audiences in the griller and storyline skills, and a `LANG-EN`/`LANG-VI` lint for evaluative verbs aimed at others' framing under `shared_understanding` (cards revised under this approval); Z6 `zcode` installer target, `doctor` reports the interpreter the plugin will use, `openpyxl` in requirements, schema documentation of `formatted_label`, single-panel titles and `direct_label_placement`.
- **Boundary:** New checks are warnings; existing benchmarks and the accepted pilot must stay valid. New fields are optional.

### D-047 — Correct the Decision Cross-References in `AGENTS.md` (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** Several section headings in `AGENTS.md` cited the wrong decisions (language rule as `D-005`, inline capture and wrap-up as `D-013`, grilling as `D-006`) and one cited `D-005b`, which does not exist. `AGENTS.md` changes only through a decision (`D-002`). The owner approved the correction in chat ("Duyệt sửa AGENTS.md").
- **Decision:** Cite the decisions that settled each rule: language `D-006`; inline capture `D-001`, `D-014`; grilling and alignment `D-001`, `D-009`; wrap-up `D-002`, `D-014`; card approval gate `D-004`, `D-005`.
- **Boundary:** References only; no rule in `AGENTS.md` changes.

### D-048 — Explorable-Deck Review: Adopt X1, X2, X4, X7 Only (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** A review of Claes Bäckman's "Beyond the stochastic Beamer parrot" article and his MIT-licensed `explorable-deck` skill (`50_evals/reports/2026-10-30_p7-explorable-deck-review-proposal.md`) triaged X1–X12 and R1–R6 and recommended X1, X2, X3, X4 and X7 as a first batch. The owner approved a narrower set in chat ("Chỉ cần làm X1, X2, X4, X7 chứ không làm cả gói").
- **Decision:** Implement, in our own code and words (ideas only, nothing copied from the source): X1 automated HTML QA, which renders every HTML slide headless at its final reveal state with the installed Edge or Chrome, saves PNGs, and reports console errors and content outside the slide frame; X2 the HTML slide counter counts main slides only (appendix slides labelled separately) and a print stylesheet prints one slide per page at its final state; X4 the `D-043` quantity check also covers `speaker_notes` and `reading_note`, warning only; X7 the orchestrator's hand-over after human G4 reminds live and hybrid presenters to rehearse with the notes.
- **Boundary:** X3, X5, X6 and X8–X12 are not approved and stay in the report; R1–R6 stay rejected. `CONF-006` and `SRC-SEC-008` are not logged. New checks are warnings; benchmarks and the accepted VCCI v2 pilot must stay warning-free. No new dependency.

### D-049 — GitHub Deck-Skill Survey: Adopt G1, G2, G3, G5, G6 Before Milestone B (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** A survey of public presentation skills (`50_evals/reports/2026-10-30_p7-github-deck-skills-survey.md`) found that the closest projects share our pipeline and differ mainly in checks. The owner approved five pre-release items in chat ("Duyệt G1, G2, G3, G5, G6").
- **Decision:** Implement in our own code and words (ideas only, nothing copied): G1 leftover placeholder text (`<…>`, TBD, TODO, XX%, `[DATA NEEDED]`, lorem ipsum, "Click to add text") warns in the slide spec and the compiled `.pptx`; G2 same or near-same main-slide takeaway titles warn; G3 a number in a title, annotation, callout, reading note or speaker note that matches no plotted value, no `source_cell_ref` cell and no number in `inputs/` warns, and the check is dropped if it cannot be made silent on the benchmarks and the VCCI v2 pilot; G5 an optional `support: supported | descriptive_only | conflicted | excluded` on `evidence_ledger` entries, where an `excluded` claim may not drive a title, a `conflicted` claim needs a reading note or appendix entry, `descriptive_only` triggers the causal-wording lint, and speaker notes may simplify a claim but never strengthen it (contract `storyline.schema.md` revised under this approval); G6 measure the compiled `.pptx` for chart alt text, title placeholders and reading order, then fix what is missing with a QA check.
- **Boundary:** New checks are warnings; new fields are optional; benchmarks and the accepted VCCI v2 pilot must stay warning-free. G4 (blind reader) and the after-B items are not approved.

### D-050 — Datawrapper Chart-Types Guide Is the Main Secondary Source for Chart Selection, Under SWD (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked to add Datawrapper's chart-types guide (https://www.datawrapper.de/blog/chart-types-guide) as "the main source for choosing chart types". `D-003` makes SWD the primary tier, and a secondary source may not override it. Two readings were offered: (a) the main secondary source for chart selection under SWD, or (b) a tier change amending `D-003`. The owner chose (a) in chat ("(a) Secondary chính (Recommended)").
- **Decision:** Register the guide as `SRC-SEC-008`, tier `secondary`. It is the first secondary reference consulted for chart-type choice and for extending the chart families, ahead of other secondary sources. Ideas that agree with SWD or fill gaps SWD leaves open go through the `D-004` batch gate as `proposed` cards; ideas that contradict an SWD-based card are logged in `20_knowledge/CONFLICTS.md` for an owner ruling.
- **Boundary:** `D-003` and `AGENTS.md` §5.3 are unchanged. Existing bans and limits in `PRIN-VIS-002` and `ANTI-VIS-*` stay in force unless a conflict is ruled otherwise. No card, skill, contract or script changes before owner approval.

### D-051 — Chart-Selection Rulings: Pies up to Three Slices, Connected Dot Plot, SWD Line Headroom, No Dual-Axis (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** The chart-selection proposal (`50_evals/reports/2026-10-30_p7-chart-selection-sources-proposal.md`) found that SWD's own chart guide (`SRC-SWD-011`) is more permissive than three accepted rules built on `SRC-SWD-004` alone, and logged `CONF-009` (dual-axis, `SRC-SEC-009`). The owner ruled in chat: pie "cho phép tối đa 3 lát"; connected dot plot "Đồng ý với SWD"; headroom "hãy làm theo SWD gợi ý"; dual-axis "đồng ý loại bỏ".
- **Decision:**
  - **Pie (amends `D-026`/`CONF-002`):** a pie may have at most three slices when the title is about one share being large or small, or about the general split; values sum to 100 %; slices are sorted largest first from 12 o'clock; labels are direct; no comparison across pies. Precise comparisons still go to bars. Radar stays behind the specialist override.
  - **Connected dot plot (revises `ANTI-VIS-002`, proposal `R3`):** "dumbbell" leaves the auto-replace list; a connected dot plot is allowed when the gap between two series is the message. It must be sorted by the gap or a stated order, colour the direction of change, and carry a reading aid when the audience may not know the form. Bubble and radar stay in the auto-replace list.
  - **Line headroom (revises `PRIN-VIS-004`, proposal `R4`):** on a non-zero value axis the data may fill at most 80 % of the axis span, following `SRC-SWD-011` §12 (about 70–80 %), replacing the 90 % project heuristic. Measured before ruling: the largest share in the five benchmarks and the VCCI v2 pilot is 53 %, so no new warning.
  - **`CONF-009` ruled:** no dual-axis charts; show an amount and a rate in two aligned panels.
- **Boundary:** Card text, `validate_spec.py` and renderers change in the implementation step, with the suite rerun; pie and connected-dot rendering arrive with their forms (proposal F8, F2). Other proposal items are still open.

### D-052 — Build the New Chart Forms Before Milestone B; Reclassify Arrow, Area, Bubble, Waffle (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** The proposal placed scatter, waterfall, heatmap table and diagrams after milestone B only to keep the first release small. Milestone B is deferred by the owner, so building them now lets B verify the full set once, at the cost of a larger surface to test. The proposal also rejected several forms for two different reasons: SWD rates them poorly for most messages, or they cannot be drawn as native editable charts. The owner chose "Làm ngay, từng dạng" and "Duyệt bảng mới" in chat.
- **Decision:**
  - **Sequencing:** build the forms now, one at a time, in this order:
    1. F1 table;
    2. F2 dot-plot benchmark with the connected dot plot;
    3. F3 100 % stacked, diverging bar and bar + target;
    4. F4 scatterplot;
    5. F5 waterfall;
    6. F6 heatmap table;
    7. F7 native-shape diagrams (process flow, timeline/Gantt, 2×2).

    Each form goes card → schema → PPTX and HTML renderers → checks → benchmark → tests, with its own approval and commit.
  - **Reclassification:**
    - **Arrow plot:** a variant of the connected dot plot (`D-051`), with an arrowhead showing the direction of change.
    - **Area:** allowed only for the three `SRC-SWD-011` §01 uses: the shaded gap between two series, a series against 100 %, and single-series panels in small multiples. No stacked area. This rules `CONF-008` (keep SWD, with SWD's narrow uses).
    - **Bubble:** specialist tier (domain-specialist override), built after the scatterplot, only with three or more variables and a size variable that differs clearly.
    - **Waffle (square area):** conditional tier for one-dimension share or progress-to-target messages, drawn as a grid of native shapes.
    - **Stay out:** treemap and stream graph (no native path; SWD keeps them exploratory or decorative).
    - **Deferred:** maps. Geographic data defaults to an ordered bar; a hex-tile map in native shapes may be revisited later.
- **Boundary:** Cards are still written and approved first (`D-004`, `D-005`); the batch-1 cards (`PAT-VIS-003`, `PRIN-VIS-007`, `ANTI-VIS-003`, revisions `R1`–`R5`) gate the first form. `CONF-007` stays open. Benchmarks and the accepted VCCI v2 pilot must stay warning-free.

### D-053 — Accept Chart-Selection Batch 1 and Rule `CONF-007` (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** The proposal (`50_evals/reports/2026-10-30_p7-chart-selection-sources-proposal.md` §3–§4) asked for batch 1 before any form is built. The owner replied "đồng ý với bạn" to the batch and to keeping SWD on `CONF-007`.
- **Decision:**
  - **New cards, accepted:**
    - `PAT-VIS-003`: selection matrix;
    - `PRIN-VIS-007`: familiarity tiers, teach-or-simplify, four-encoding limit, no choice for looks;
    - `ANTI-VIS-003`: precise comparisons encoded by area or angle.
  - **Revisions:**
    - `R1`: `PRIN-VIS-001` points to the matrix;
    - `R2`: `PRIN-VIS-002` becomes Tier 1 of `PRIN-VIS-007`, with pies per `D-051`;
    - `R3`: `ANTI-VIS-002`, connected dot plot per `D-051`;
    - `R4`: `PRIN-VIS-004`, 80 % headroom per `D-051`;
    - `R5`: `ANTI-VIS-001`, clustered bars ≤ 3 series per category.
  - `ZOOMED_AXIS_MAX_DATA_SHARE` becomes 0.8.
  - **`CONF-007` ruled:** keep SWD. Novelty, variety or attention is not a valid reason to choose a form.
- **Boundary:** Card checks that need new spec fields or validator code are written into the cards as **planned enforcement** and land with the forms (`D-052`), each warning-only and kept silent on the benchmarks and the VCCI v2 pilot. Only the 0.8 threshold changes in code now. The only skill change binds the three new cards in `deck-visual-planner` "Chart rules" (owner approved the wording in chat, "Cho phép"; 9,130 → 9,549 bytes).

### D-054 — Diagram Capability From the `diagram-design` Review: Triage, Waves, Draft Cards (2026-10-30)
- **Status:** Accepted
- **Context & Trade-off:** Diagrams are the plugin's weakest area: the only non-chart content is up to four step cards on `statement_or_transition` slides, with no diagram contract, renderer, selection rules or checks. A review of `cathrynlavery/diagram-design` (MIT; `50_evals/reports/2026-10-30_p7-diagram-design-review-proposal.md`) found a transferable method: a draw-or-not gate, complexity budgets, a focal rule, connector discipline, honest geometry, parametric layouts, and geometry verified by a checker. Its HTML/SVG medium and visual skin do not fit an editable-`.pptx` pipeline. The owner replied "Duyệt theo khuyến nghị".
- **Decision:**
  - **Triage:** adopt D1–D15 (D2 and D17 adapted), defer D16 (diagram import), reject R1–R4.
  - **Diagram waves** (inside `D-052`'s F7):
    - F7a: process / step flow, timeline / roadmap, 2×2 matrix (positioning or scenario variant);
    - F7b: decision flowchart, swimlane, tree;
    - F7c (optional): funnel / pyramid, cycle / flywheel, fishbone.
  - **Architecture:**
    - a parametric `diagram_spec` (the agent declares content; the renderer computes geometry);
    - native PowerPoint shapes with glued elbow connectors;
    - an HTML/SVG mirror;
    - a geometry QA check with adversarial fixtures.
  - **Cards to draft:** `PRIN-VIS-008`, `PAT-VIS-009`, `PAT-DSN-006`, `ANTI-VIS-004`. They are drafted now as `draft`/`proposed` and accepted by a later owner batch review.
  - **Source:** register the repository as `SRC-SEC-010` (secondary, ideas only).
  - **Order:** `D-052` is unchanged: F1 table next; F7a after F6.
- **Boundary:** No skill, contract or script changes until the cards are accepted and each wave's design is approved. The installed `diagram-design` skill is not used to produce deck diagrams (`ANTI-VIS-002`).

### D-055 — F1 Table Slide: `data_table` Layout and `PAT-VIS-006` (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** `D-052` puts the table slide first among the new forms. The design proposal (`50_evals/reports/2026-10-30_p7-f1-table-slide-design-proposal.md`) set out nine decisions, T1–T9. The owner replied "Duyệt, làm F1".
- **Decision:**
  - **Card:** accept `PAT-VIS-006` (use a table for look-up; design it to scan).
  - **Implement T1–T9:**
    - **T1:** `layout_type: data_table` with a `table_spec` object; annotations and callout in the bottom strip.
    - **T2:** every numeric cell is traced through `source_cell_ref` (error if missing or unresolved); table numbers count as shown values for the `D-049` G3 check.
    - **T3:** a main-deck table in a `live`/`hybrid` deck warns above 6 data rows or without a focal row/column; appendix tables are exempt.
    - **T4:** ≤ 12 data rows and ≤ 6 columns (warning).
    - **T5:** at most one focal row, one focal column or three focal cells, shown as accent text with a bold row label and no fills.
    - **T6:** one level of column groups, an optional summary row, `row_order` natural or by a named column.
    - **T7:** no banded style; thin horizontal rules only; text left, numbers right; one number format per column; a new `table_cell` type size of 10.5 pt standalone and 14 pt live/hybrid.
    - **T8:** header row flagged in PPTX; semantic `<table>` in HTML.
    - **T9:** an appendix store scorecard in `bench_en_coffee_two_tier`; Vietnamese tables covered by regression tests.
- **Boundary:**
  - New checks are warnings, except untraced cells and contract errors.
  - Existing benchmarks and the accepted VCCI v2 pilot stay warning-free.
  - Heatmap fills (F6), sparklines, row groups and multi-slide tables are out of scope.

### D-056 — F2 Dot Plots, Connected Dots and Arrows; Lighter Gridlines in All Charts (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:**
  - The F2 proposal (`50_evals/reports/2026-10-31_p7-f2-dot-plot-design-proposal.md`) prototyped three native connectors in PowerPoint:
    - line-chart high-low lines, which follow edits to the data;
    - XY-scatter custom error bars, which carry literal lengths;
    - error bars with an arrowhead.
  - The owner asked for a clearer arrowhead and lighter gridlines, then replied "Duyệt, làm F2".
- **Decision:**
  - **Card:** accept `PAT-VIS-005`.
  - **Implement P1–P10:**
    - **P1:** `orientation: vertical | horizontal` on `dot_plot`; horizontal is an XY scatter with text-box row labels.
    - **P2:** `dot_style: single | connected`; connected needs exactly two series, start then end.
    - **P3:** `connector: line | arrow`. A line is a high-low line when vertical and an error bar when horizontal. An arrow is an error bar with a large arrowhead whose tip stops at the end dot's edge. Connectors are drawn in `#8C8C8C`.
    - **P4:** direction shows by the arrow or the end dot's tier.
    - **P5:** `category_order: by_gap | by_value | natural`, with a warning when the data break the stated order.
    - **P6:** a connected dot plot without a reading aid warns.
    - **P7:** existing labels and headroom apply; no gap labels.
    - **P8:** a `line_chart` with more than five series and no focal tier warns.
    - **P9:** an appendix connected dot plot in `bench_en_software_1plus4`.
    - **P10:** value gridlines in every chart are drawn in a new palette role `gridline_hex` (default `#E5E7EB`, 0.5 pt); axis and zero lines keep `axis_and_grid_hex` (`#D1D5DB`).
- **Boundary:** New fields are optional and default to today's behaviour. New checks are warnings, except the two-series rule. Benchmarks and the accepted VCCI v2 pilot must stay warning-free. Gap labels, per-direction connector colours, range dots and lollipops are out of scope.

### D-057 — F3 Bar Forms Approved; One House Style for Non-Data Lines (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The F3 proposal (`50_evals/reports/2026-10-31_p7-f3-bar-forms-design-proposal.md`, B1–B9) was approved in chat ("Duyệt làm F3"). The owner added that line weights and greys must follow one shared style, as set for F2 (`D-056`). The owner closed the session before implementation; F3 is built in a fresh session.
- **Decision:**
  - **Card:** accept `PAT-VIS-004` when F3 is implemented.
  - **Implement B1–B9 as recommended.**
  - **Non-data lines use one house style in every renderer (PPTX, HTML, PNG) and every chart family:**

    | Line | Colour | Weight |
    |---|---|---|
    | Value gridlines and row guides | `gridline_hex` `#E5E7EB` | 0.5 pt |
    | Axis and zero lines | `axis_and_grid_hex` `#D1D5DB` | — |
    | Connectors and arrows | `#8C8C8C` | 1.75 pt |
    | Stacked-segment separators | white | 0.75 pt |
    | Table rules (`D-055`) | header ink, rows `#D1D5DB` | header 1 pt, rows 0.5 pt |

    New forms reuse these constants (`GRIDLINE_HEX`, `CONNECTOR_HEX` in `pptx_renderer.py`) and add no new greys or weights without a decision.
- **Boundary:** As `D-052`–`D-056`: new checks are warnings except structure errors; benchmarks and the accepted VCCI v2 pilot stay warning-free; one commit after the owner approves it.

### D-058 — No Defensive Caveats on Cards; Never Tell the Audience How to Read (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** Reviewing the F3 benchmark render, the owner rejected a highlighted side card on the appendix slide of `bench_vi_briefing_no_ask` ("Nhóm trên 50 thành viên chỉ có 18 hợp tác xã trả lời, nên cần đọc thận trọng") as a repeat of the `D-035` failure: a defensive method caveat shown where an insight belongs. The root cause was the `D-035` Q2 clause that let "a limitation that changes the interpretation" sit in an annotation; slide 2 of the same benchmark carried the same kind of card. The owner added that slides must never instruct the audience how to read them.
- **Decision:**
  - **Cards carry insights and implications drawn from the data.** Annotations and callouts never hold method caveats (sample size, reliability, "read with caution"). An essential caveat is the `reading_note`, the quiet line directly above the source line; otherwise it is dropped (the source line already gives `n`) or goes to speaker notes. A caveat that contradicts the title changes the title. This replaces the `D-035` Q2 clause on limitations in annotations.
  - **No reader instructions.** No slide text tells the audience how to read the slide: never "cần đọc" in Vietnamese or the equivalent in any language ("should be read", "read this as", "read with caution"). Reading notes state facts about the chart (unit, base, coverage, encoding).
  - **Enforcement:** `validate_spec.py` raises errors for both (`DEFENSIVE_CAVEAT_RE` on cards; `READER_INSTRUCTION_RE` on all slide text). `PRIN-TTL-003`, `CHK-REV-002` (G4.13), `PRIN-VIS-007`, the glossary entry *Reading Note* and the three deck skills were revised; slides 2 and 5 of `bench_vi_briefing_no_ask` now carry implication callouts.
- **Boundary:** These are errors, not warnings, by the owner's ruling ("Đừng bao giờ lặp lại lỗi này nữa").

### D-059 — What Side Cards Are For; Reading Guidance Lives in Speaker Notes (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** Refining `D-058` in chat, the owner set what the side cards are for, and where guidance on how to read a chart belongs.
- **Decision:**
  - **A side card (annotation or callout) does one of three jobs:**
    - explains, beyond what the chart shows, why that information matters (answering the audience's unspoken "why does this matter?");
    - states the implication of the data;
    - or suggests an action.

    A card that only restates the title or subtitle without widening or deepening it is dropped, and the space stays empty.
  - **How to read a chart is said by the presenter.** The encoding, the sort order and what a mark or line joins go in the speaker notes. They never go in a card or a `reading_note`. The `reading_note` keeps only facts about unit, base or coverage, and an essential caveat (`D-058`). Reading aids for less familiar forms (`PRIN-VIS-007`) are speaker notes in every delivery mode.
  - **Enforcement:**
    - `validate_spec.py` warns when a card's words are mostly the title's and subtitle's (`CARD_REPEAT_SHARE` 0.7), and when a `reading_note` explains how to read the chart (`READING_GUIDE_RE`).
    - Connected dot plots need speaker notes as their reading aid.
    - Revised: `PRIN-TTL-003`, `PRIN-VIS-002`, `PRIN-VIS-007`, `PAT-VIS-005`, `CHK-REV-002`, the glossary and three skills.
  - **Benchmark changes:**
    - coffee slide 2 drops a card that repeated its title;
    - the software appendix replaces a repeating card with an action, and moves its reading note into two speaker-note build steps;
    - the briefing appendix moves its reading note into the speaker notes.
- **Boundary:** Paraphrased repetition below the threshold remains a G4 reviewer judgement (`G4.1`).

### D-060 — F3 Owner Choices: Mode Tints, Native Legend, White Ink on Saturated Fills, Focal on the Baseline (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** After the F3 commit (`ff8c96b`), the owner compared rendered options for four implementation choices and picked "1B, 2B, 3B, 4A" in chat. Option 1B (`#FBB070`) is 1.82:1 on white, below the 2.0:1 tier-2 floor for projected decks (`PRIN-DSN-007`). The owner then chose to apply it by delivery mode.
- **Decision:**
  1. **Diverging tints by delivery mode:**
     - each side of a diverging scale steps from a kit colour to its tier-2 tint for the deck's delivery mode;
     - the comparison side's tint is the new `comparison_tier2` in `colour_kits.yaml`. Orange: `#9FC4EE` / `#86B0DA`. Blue: `#FBB070` (standalone) / `#F0974A` (live and hybrid);
     - the other kits have no tested tint yet;
     - the contrast floors still apply, so `#FBB070` fails in projected decks.
  2. **Native legend on horizontal stacks:**
     - horizontal stacks with more than one series carry a PowerPoint legend above the plot, in spec order. This replaces the segment-name row;
     - a diverging stack is drawn outward from zero, so its series order is not the answer order. Legend-only empty series in spec order carry the legend, and the drawn series are hidden from it;
     - HTML and PNG draw the same legend row.
  3. **Inside-label ink:** white on saturated fills that reach 3:1 with white; dark ink on greys and pale tints. This restores white labels on `#D95F02`, as before F3.
  4. **Focal segment on the baseline:** kept (`bench_en_software_1plus4` slide 1 lists Skyline first).
- **Boundary:** Implemented in one commit after the owner approves it.

### D-061 — `claude-slides` Review: Owner Picks Among Rendered Options (2026-10-31)
- **Status:** Accepted (visual options only; the rest of the proposal's §6 is still open)
- **Context & Trade-off:** The `claude-slides` review (`50_evals/reports/2026-10-31_p7-claude-slides-review-proposal.md`) showed four PowerPoint-rendered option pairs and recommended 1A, 2A, 3A and 4B. The owner picked "1A, 2B, 3B, 4B" in chat and gave reasons for 2B, 3B and 4B. The agent's objections (a second colour set for dark slides, toner in printed decks, an empty third beside the decision card) were weighed and set aside by the owner.
- **Decision:**
  1. **1A:** content slides keep the pure white background.
  2. **2B:** key slides use a dark background so they stand apart from ordinary slides. Key slides are **section dividers** and **conclusion or decision slides**. A dark slide gets its own compatible colour set: light ink, a muted tone, the header rule, the source line and lifted accent tints for Color Tie spans. Every contrast floor still applies against the dark background.
  3. **3B:** on statement and conclusion slides, the main sentence's card spans two thirds of the body width, aligned to the step grid. The remaining third may hold an image or illustration. Under `ANTI-DSN-002` it must carry content (supplied by the user and referenced in the slide text or speaker notes); otherwise the third stays empty.
  4. **4B:** big-number tiles are an accepted slide form. Each tile has a large number with a short caption below. The owner's reason: the tiles create a focal point and are more visually compelling.
- **Boundary:**
  - Design details go through a proposal and owner approval before code: how a slide is marked "key", a section-divider layout, the dark colour set per kit, the image slot, and the tile rules.
  - 4B still needs a primary SWD source for big-number (simple text) slides (BACKLOG).
  - Implemented in one commit after approval.

### D-062 — `claude-slides` Review: Remaining Rulings, Key-Slide Marking and Section Dividers (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** After `D-061`, the owner answered four questions and accepted every recommended answer. On the big-number source, the owner wrote: look for a public SWD article, and if there is none, look for another source on the internet.
- **Decision:**
  1. **Triage accepted as proposed:**
     - adopt S1, S2, S4;
     - adapt S3, S5, S6, S7;
     - reject S9's accent-coloured slide and S12–S15;
     - defer S16.
  2. **Recommendations R1–R7 accepted**, in this order: R1 (keep a hand-edited `.pptx` before rebuild), R3 + R4, R2, R6. R7 (big-number tiles, `D-061` 4B) follows once its source is registered. R5 goes into the F7a/F7b proposals.
  3. **`SRC-SEC-011` registered:** ideas only, with the provenance caveat recorded.
  4. **`CONF-010` ruled:** keep SWD takeaway titles.
  5. **Key slides (`D-061` 2B):**
     - an explicit spec field (working name `emphasis: key`) is set at G3;
     - section dividers and the closing conclusion or decision slide default to it;
     - the validator caps how many slides carry it.
  6. **Section divider layout:** a new `section_divider` layout ships in the same batch as the dark key slides. It holds a title plus one line naming the question the section answers.
- **Boundary:**
  - Each batch goes through a design proposal (rendered options where a look is open), owner approval, implementation, the full suite and one commit.
  - The cap value, field name and dark colour sets are settled in the 2B proposal.

### D-063 — Dark Key Slides and Section Dividers (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The 2B proposal (`50_evals/reports/2026-10-31_p7-2b-key-slides-design-proposal.md`) showed PowerPoint-rendered options for the key-slide background, cards on dark, and the section divider. On a dark background four of the five kit focal colours fail 3:1, while every kit's live tier-2 tint passes 4.5:1. The owner picked "1A, 2A, 3B" and approved the remaining design points as recommended.
- **Decision:**
  1. **Background (1A):** key slides use the neutral dark `#1E2A38` with `neutrals_dark` text colours (`#F3F4F6` ink, `#AEB8C4` muted, `#3B4A5C` rule). The focal role on a dark slide (Color Tie spans, section number) uses the kit's `tier2.live` tint in every delivery mode.
  2. **Cards (2A):** cards keep their light fills and light-theme text on key slides.
  3. **Section divider (3B):** a new `section_divider` layout: a large section number in the lifted tint, then the section title and a one-line `section_question` in the muted tone, set in the middle band. The title stays in the title placeholder.
  4. **Marking:** `layout_spec.emphasis: standard | key`. Dividers are always `key`. The closing decision `statement_or_transition` slide of the main deck defaults to `key`; any other slide needs `emphasis_reason`.
  5. **Scope:** only non-chart slides can be `key` in this batch (error otherwise).
  6. **Caps (warnings):** at most two key slides besides dividers; no two key slides in a row; dividers suggested only for main decks of 8 or more slides with at least 3 sections.
- **Boundary:** the bright focal background (`SRC-SWD-012` §01, option 1C) is not adopted for key slides; it is reconsidered for big-number tile slides in the 3B + 4B proposal. Implemented in one commit after the owner approves it.

### D-064 — Two-Thirds Decision Card, Image Slot, Big-Number Tiles and the Spotlight Slide (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The 3B + 4B proposal (`50_evals/reports/2026-10-31_p7-3b-4b-card-and-tiles-design-proposal.md`) showed PowerPoint-rendered options for the right-third slot, tile number colour, tile-slide background and number count. The owner approved every recommendation ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Two-thirds card (3B):** on `statement_or_transition` slides the body is a grid of `max(3, steps)` columns; the main-sentence card spans all columns but the last.
  2. **Image slot (1A/1B by rule):** optional `word_jobs.side_image` (`path` in `inputs/`, `alt_text`, `referenced_in: slide_text | speaker_notes`) fills the last column beside the card, fitted without cropping. Without such an image the third stays empty (`ANTI-DSN-002`).
  3. **Big-number tiles (4B, R7):** `word_jobs.step_style: big_number`; each step's `title` is the shown number (≤ 8 characters), `description` the caption (≤ 12 English words or ≤ 20 Vietnamese syllables), `source_cell_ref` required, `focal: true` on at most one tile, which takes the focal colour (2B). One tile sits in the last column beside the card; two or three form a row; never more than three. Primary source `SRC-SWD-012`.
  4. **Spotlight (3C):** `layout_spec.emphasis: spotlight` only on a `big_number` slide, at most once per deck: background in the kit focal colour when white text reaches 4.5:1 on it, else the kit's darker card shade (orange `#A74A02`, 5.80:1); all text white; cards lose their fill. Light (3A) stays the default; `key` (3B) remains available.
  5. **Benchmark:** `bench_vi_briefing_no_ask` slide 4 becomes a three-tile slide with one focal tile.
- **Boundary:** implemented in one commit after the owner approves it.

### D-065 — F4 Scatterplot (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The F4 proposal (`50_evals/reports/2026-10-31_p7-f4-scatterplot-design-proposal.md`) showed native PowerPoint XY-scatter options for sections, point labels and a trend line, built from the coffee store scorecard. The owner approved every recommendation ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Form:** `chart_family: scatter_plot`; series are point groups by `visual_role`; each point carries `category` (name), `value` + `source_cell_ref` (y) and `x_value` + `x_source_cell_ref` (x).
  2. **Sections (1B):** `reference_lines` (at most one per axis, dashed, native two-point series) and `section_labels` (at most four, ≤ 4 words, placed in data coordinates).
  3. **Labels (2A):** focal points are labelled; `label_points: all` is allowed up to 10 points.
  4. **Trend line (3A):** none by default; `trend_line: linear` only with `trend_reason` (`SRC-SWD-011` §15, `PAT-VIS-003`).
  5. **Checks:** traced x and y values, points inside the axes, causal-wording warnings on every scatter slide, a teaching aid in live decks (`PRIN-VIS-007`), a warning under five points.
  6. **Card:** `PAT-VIS-010` is drafted for the next card batch review; skills name the fields, not the card, until it is accepted.
  7. **Benchmark:** `bench_en_coffee_two_tier` gains an appendix scatter slide beside the store table.
- **Boundary:** implemented in one commit after the owner approves it.

### D-066 — Card Batch Review: Six Cards Accepted (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The owner reviewed the six pending cards with a recommendation for each and approved all of them ("Duyệt cả hai").
- **Decision:**
  1. **Accepted:** `PAT-VIS-010`, `ANTI-TTL-003`, `PRIN-VIS-008`, `PAT-VIS-009`, `PAT-DSN-006`, `ANTI-VIS-004` (76 accepted cards, none pending).
  2. **Skills now name** `PAT-VIS-010` (visual planner) and `ANTI-TTL-003` (storyline builder), both already enforced by the validator.
  3. **The four diagram cards** are bound in the visual planner as a single row (the lint requires every accepted card in a skill): until diagram types exist in `slide_spec` (F7a–F7c) it sends the slide to step cards or a table; their checks remain planned.
- **Boundary:** no code change; checks for the diagram cards arrive with F7.

### D-067 — F5 Waterfall (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The F5 proposal (`50_evals/reports/2026-10-31_p7-f5-waterfall-design-proposal.md`) showed PowerPoint-rendered options for the scale, connectors, order and colour, built from the coffee roles data. The owner approved every recommendation ("Duyệt cả hai").
- **Decision:**
  1. **Scale (1B):** `waterfall_mode: changes_only` when the largest change is under 10 % of the pillar (changes grow from a zero-length start, a derived net bar closes them, the start value is named in the chart title); `full` otherwise; never a truncated axis. In the changes-only form losses hang below zero.
  2. **Connectors (2B):** thin lines at the running total, on by default (`connector_lines`).
  3. **Order and colour (3A):** gains first, then losses; totals grey, losses in the focal colour, gains in its tint; no subtotals.
  4. **Form:** `chart_family: waterfall_chart`; one series; each point has `step_type` (`start`, `delta`, `total`), a signed `value` and `source_cell_ref` (`aggregation: diff` for a difference of two cells). Native stacked column with a hidden base series; labels inside tall bars and beside thin bars through the base series.
  5. **Checks:** the end bar equals the start plus the changes, the axis includes zero (the full form starts at zero), no subtotals, one series, no bar crossing zero, bar count, slivers, order, a teaching aid in live decks.
  6. **Card:** `PAT-VIS-011` is drafted for the next card batch review; skills name the fields, not the card, until it is accepted.
  7. **Benchmark:** `bench_en_coffee_two_tier` gains an appendix waterfall from `roles.csv` (baristas −22, supervisors −6, managers −2, net −30).
- **Boundary:** implemented in one commit after the owner approves it.

### D-068 — F6 Heatmap Table (2026-10-31)
- **Status:** Accepted
- **Context & Trade-off:** The F6 proposal (`50_evals/reports/2026-10-31_p7-f6-heatmap-table-design-proposal.md`) showed PowerPoint-rendered options for scale scope, ramp, dark end, steps, scale key and focal row, built on the coffee store scorecard and an illustrative quarterly matrix. The owner approved every recommendation ("Duyệt, theo khuyến nghị").
- **Decision:**
  1. **Scale (1A/1C):** `heatmap.scale: shared` when all shaded columns share a unit and meaning (every shaded column states `unit`); `per_column` (default) otherwise.
  2. **Ramp (2B/2C):** one hue in the kit's comparison colour (the kit's focal colour stays free for the focal row); `scale_type: diverging` only for a signed column with a named `midpoint` inside the data range, with the focal hue on one side and the comparison hue on the other.
  3. **Dark end (3B):** every shaded column states `dark_end: high | low`, the end the title names; for a diverging column it is the end that takes the focal hue.
  4. **Steps (4B):** five equal steps by default (3–7 allowed, odd for a diverging scale); `steps: 0` gives a continuous fill.
  5. **Scale key (5B):** drawn above the table for shared scales (and continuous fills); none for per-column scales, whose cells carry the numbers.
  6. **Focal row (6C):** with a heatmap only the row label takes the accent colour and weight; shaded cells keep the heat ink.
  7. **Contract and checks:** `table_spec.heatmap`; errors for a shared scale across different units, a missing `dark_end`, a diverging column without a midpoint inside the data, a non-numeric or unknown column, and a bad step count; warnings for more than four per-column scales, grids beyond 12 rows × 8 columns, ink below 4.5:1, a kit without a comparison colour (grey ramp) and a live deck without speaker notes. Summary rows are never shaded.
  8. **Benchmark:** slide 5 of `bench_en_coffee_two_tier` becomes a heatmap table (3B, per-column scales, no key).
  9. **Card:** `PAT-VIS-006` (accepted) gains the heatmap section; the change goes through the next card review.
- **Boundary:** implemented in one commit after the owner approves it.

### D-069 — F7a Diagrams: Process Flow, Timeline, 2×2 Matrix (2026-11-01)
- **Status:** Accepted
- **Context & Trade-off:** The F7a proposal (`50_evals/reports/2026-11-01_p7-f7a-diagram-design-proposal.md`) showed PowerPoint-rendered options for the process form, focal step, timeline form and 2×2 form on illustrative hiring content. The owner approved every recommendation ("Duyệt, theo khuyến nghị").
- **Decision:**
  1. **Process (1A, 2A):** `process_flow` with `style: boxes` (glued arrows) by default and `numbered` (no arrows) for non-sequential or long lists; no chevrons; the focal step is an accent fill with white ink on the kit's darkened shade.
  2. **Timeline (3A, 3B):** one `timeline` type with `form: milestones | bars`; spacing follows real dates; never equal spacing (`ANTI-VIS-004`); optional "today" marker.
  3. **2×2 (4A, 4B):** one `matrix_2x2` type with `variant: positioning | scenario`; items never on an axis.
  4. **Contract:** a new `layout_type: diagram` with a `diagram_spec` (`diagram_type`, `g3_tradeoff_record`, `diagram_title`, `alt_text`, one type block); the agent declares content and the renderer computes geometry on a grid; reveal steps may list `visible_item_ids`.
  5. **Checks:** dated or numeric items carry `source_cell_ref`; one or two focal elements; type budgets; an axis band for 2×2 items; `alt_text`; a geometry check on the model and a glued-connector check on the `.pptx`.
  6. **Benchmark:** three appendix slides in `bench_en_coffee_two_tier` (hiring steps, hiring timeline, effort and recovery matrix).
  7. **Delivery:** three commits under this approval (process flow with the shared contract and geometry check, then timeline, then 2×2); a card review for `PAT-VIS-011`, the `PAT-VIS-006` heatmap section and the `R5` additions to the four diagram cards comes before F7b.
- **Boundary:** each step runs the full suite before its commit.

### D-070 — Card Batch Review: Waterfall, Heatmap Section and Diagram Construction Rules (2026-11-04)
- **Status:** Accepted
- **Context & Trade-off:** The owner reviewed eight items with a recommendation each (handoff `2026-11-04_1850_*` §5) and approved all of them ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **`PAT-VIS-011` accepted**, stating that changes-only losses hang below zero; the `D-067` deviation is confirmed. The skills name the card.
  2. **`PAT-VIS-006` §4.1** (heatmap) accepted as written; `SRC-SEC-009` joins its sources.
  3. **`R5` rules (`SRC-SEC-011` §D) added:** `PRIN-VIS-008` (fewer columns, merged steps or a wrapped chain, never narrower boxes or smaller type; fill the body height; the meaning survives without the lines; the 9-node budget stays); `PAT-DSN-006` (grid first, connectors after; loop-backs outside); `PAT-VIS-009` (a swimlane hand-off keeps its column when the lanes between are free; one shared trunk for a tree bus; answers at the exit).
  4. **Not adopted:** `R5`'s "answers inside the child box"; answers stay beside the line at the decision's exit (`PAT-DSN-006`), because a node with two ways in would carry a false answer.
  5. **`ANTI-VIS-004`** gets no `R5` rule; the four diagram cards' §4 now list the checks `D-069` implemented at their real severity, with F7b/F7c checks still planned.
- **Boundary:** one commit, after lint and the full suite.

### D-071 — F7b Diagrams: Decision Flowchart, Swimlane, Tree (2026-11-04)
- **Status:** Accepted
- **Context & Trade-off:** The F7b proposal (`50_evals/reports/2026-11-04_p7-f7b-diagram-design-proposal.md`) showed PowerPoint-rendered options for flowchart layout, answer labels, swimlane hand-offs and tree direction. The owner approved every recommendation ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Flowchart (1A):** `decision_flow`; the main path runs left to right on one row, each decision's other exit drops to a second row (a third exit to a row above) and may rejoin a later main-path node; a main path over five nodes is split, never turned vertical.
  2. **Answers (2B):** every decision exit carries an `answer` (≤ 14 characters) beside the connector at the exit.
  3. **Swimlane (3A):** `swimlane`; a hand-off keeps its column when the lanes between are free, else moves one column; the focal hand-off is an accent connector with a short label.
  4. **Tree (4A/4B):** one `tree` type, `direction: right` by default and `down` for org charts; bus connectors share one trunk; `additive: true` checks that children sum to their parent.
  5. **Routing:** glued native connectors restricted to five routes (straight, L, Z, rotated L, rotated Z); PowerPoint's re-routing after a hand move is checked by hand and reported in step 1.
  6. **Contract and checks:** as the proposal §4.1–§4.3.
  7. **Benchmark:** appendix slides in `bench_en_coffee_two_tier`, adding a short hiring paragraph to its fictional source report.
  8. **Delivery:** three commits under this approval (flowchart with shared routing, then swimlane, then tree).
- **Boundary:** each step runs the full suite before its commit.

### D-072 — F7c Diagrams Not Built (2026-11-04)
- **Status:** Accepted
- **Context & Trade-off:** After F7b the owner declined the optional F7c wave (funnel/pyramid, cycle, fishbone).
- **Decision:** F7c is not built. `PAT-VIS-009` keeps those rows as guidance; until a type exists in `slide_spec`, `G3` uses step cards, a table or a chart (`PAT-VIS-009` §3 "Availability").
- **Boundary:** can be reopened by the owner; any reopening goes through a proposal with rendered options.

### D-073 — Knowledge Intake: Practical Charts and Schwabish Tables (2026-11-04)
- **Status:** Accepted
- **Context & Trade-off:** The owner sent `SRC-SEC-012` (Practical Charts page) and `SRC-SEC-013` (Schwabish 2020, ten guidelines for tables) and approved the triage with "Duyệt theo khuyến nghị" (nine items, one recommendation each).
- **Decision:**
  1. **Order by category scale (owner's rule):** nominal categories are sorted by value; ordinal categories (time, ages, Likert and other answer scales) keep their order. New optional panel field `category_scale: nominal | ordinal`, checked against `category_order` and the data (warnings); `PAT-VIS-004` and `PAT-VIS-005` revised; glossary terms Nominal categories and Ordinal categories; "Other" or "Don't know" last in a sorted nominal list.
  2. **Mark the event on the chart, phase 1:** new card `PAT-VIS-012` (`proposed`, owner batch review pending); `annotation.anchor_end_data_point` for a span; validator checks that an anchor exists, a span runs forward and a panel carries at most two marked notes. Phase 2 (a band and a mark drawn on the native chart) waits for a PowerPoint-rendered mock-up.
  3. **Tables (`PAT-VIS-006`):** unit said once (warning when every cell of a column of three or more repeats it), precision (warning at three or more decimals), reading direction by spacing, optional visual layers named in the card (only the heatmap is built).
  4. **Backlog, not built:** row groups in the first column with white space between groups; a distinct summary column; data bars, up/down marks and sparklines in a table.
  5. **Not adopted:** many marked outlier cells in a large table (`CONF-011` ruled: keep one row, one column or at most three cells); phone-width, feed and byline rules of `SRC-SEC-012`.
  6. **Fixtures:** coffee table `sales` column now carries `%` in its header only; the Vietnamese benchmark's annotation anchor names the plotted category (`Quý 3`).
- **Boundary:** the card revisions in 1 and 3 are the edits the owner approved; `PAT-VIS-012` stays unbound in the skills until accepted. One commit after lint and the full suite.

### D-074 — Mark the Event on the Chart, Phase 2 (2026-11-04)
- **Status:** Accepted
- **Context & Trade-off:** The owner saw four PowerPoint-rendered mock-ups (`50_evals/reports/2026-11-04_p7-mark-event-phase2-proposal.md`) and approved every recommendation ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Band colour:** a neutral light grey (background mixed with the muted text colour), not the accent tint.
  2. **Notes on the chart**, at most two per panel; a card only for an unanchored note, a note over the word cap (9 English words, 14 Vietnamese), or one with no clear spot beside the data.
  3. **Point anchor draws a ring, span anchor draws a band** (`anchor_end_data_point`).
  4. **Scope:** `line_chart` and `vertical_bar_chart` panels in the PowerPoint renderer; the HTML renderer follows in a second step.
  5. **Not built:** grouping the marks with the chart (not checked in PowerPoint); dense charts fall back to a card instead.
- **Boundary:** `PAT-VIS-012` stays `proposed` until the owner's card batch; the skills do not name it yet. One commit after lint and the full suite.

### D-075 — Deck Structure and Slide Layout Intake (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner read the 13-item proposal with seven PowerPoint-rendered mock-ups (`50_evals/reports/2026-11-04_p7-structure-layout-proposal.md`; sources `SRC-SWD-006` re-read with its figures, `SRC-SEC-014` new, weak secondary) and approved every recommendation ("Duyệt khuyến nghị").
- **Decision:**
  1. **Executive summary (adapt):** optional slide right after the title slide; on by default for `standalone` or `hybrid` with `resistance_assessment: none_identified`, off by default for `live`, switchable at `G2`. With mapped skeptics it states the question, the scope and the action asked, and the indictment of the status quo stays in `falling_action`. Title is a claim (`CONF-010`); 2-4 points, one per section, each a bold lead sentence plus at most one sentence and the slides that prove it; rows form by default, columns only when each point carries two or more sentences; no "ask" card when the title already states the action. New card `PAT-STR-004` (`proposed`). Rules `CONF-012`.
  2. **Title slide (adopt):** on by default; deck title, audience line, date, presenter from the brief; outside the key-slide budget; no bracketed placeholder may reach the output.
  3. **Sections as distinct groups (adapt):** each section has a claim; claims do not overlap, together prove the Big Idea and read as the executive summary; `PRIN-STR-004` revised for two levels of horizontal logic.
  4. **Panel findings (adopt):** `ChartPanel.panel_headline` (a claim) on paired and comparison panels and the large panel of `1_plus_4_grid`; `panel_text` (≤ 2 lines) only in `standalone` or `hybrid`. Mock-up L1-B is the default, L1-C the standalone form. With headlines the per-panel cards under the charts are not drawn. `PAT-DSN-001` revised in place.
  5. **Evidence columns (adopt):** new `layout_type: evidence_columns` (one recommendation, 2-3 criteria columns, one small chart each); `PAT-DSN-001` gains it; `PAT-STR-003` names it for a standalone closing slide.
  6. **Footer with slide number (adopt):** on every slide except the title slide and dividers; a short deck name before it in `standalone` and `hybrid`.
  7. **Backlog:** side text level with the focal marks (renderer alignment).
  8. **Rejected or unchanged:** SCR (maps onto the narrative arc); closing with 3-5 points (`CONF-014` ruled, keep `PAT-STR-003`); context band under the title; full-text slides outside the executive summary; side-banner titles and icons (`CONF-013` ruled, keep SWD); full-slide graph (already `one_sided_*` in `live`).
- **Build order:** 4 → 6 → 1 with 3 → 2 → 5. Each step: schema, validator, both renderers, regression tests, one benchmark slide, then the suite.
- **Boundary:** card revisions in 1, 3, 4 and 5 are the edits the owner approved; `PAT-STR-004` stays unbound in the skills' card lists until accepted, but the skills may run the executive-summary step under this decision.

### D-076 — Evidence Columns: Recommendation Line Under the Columns (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner saw the first render of the evidence-columns slide (`D-075` item 5, proposal mock-up L3 put the line between the title and the columns) and found it heavy: after the title and subtitle the reader had to read a second sentence before reaching any chart.
- **Decision:** On `evidence_columns` the `recommendation_line` sits under the columns, above the reading note and the source line. The columns come straight after the title and subtitle. All other `D-075` rules for the layout stand.
- **Boundary:** `PAT-DSN-001`, `PAT-STR-003` and `deck-visual-planner` revised in place; renderers, previews and tests follow the new order.

### D-077 — Card Batch Review: PAT-STR-004 and PAT-VIS-012; Checklist PDFs (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner reviewed the two `proposed` cards left by `D-073` and `D-075` and accepted both; asked for the original Schwabish PDF to be deleted; and asked whether two vendor checklist PDFs are worth using.
- **Decision:**
  1. **`PAT-STR-004` and `PAT-VIS-012` accepted** (79 accepted cards). The skills now name them: `deck-storyline-builder` and `deck-visual-planner` (`PAT-STR-004`), `deck-visual-planner` and `deck-builder` (`PAT-VIS-012`).
  2. **Schwabish original deleted** from `20_knowledge/` after its SHA-256 matched the copy in `10_sources/raw/` (`SRC-SEC-013`).
  3. **Checklist PDFs not taken in as sources.** `The-AI-Evaluation-Checklist-Printable.pdf` and `The-Chart-Clarity-Checklist-BW.pdf` are vendor one-pagers; each of their checks is already covered by a card or a machine check, and one figure in them (70 % forgotten in a day) has no source. They are left out of `SOURCES.md` and the knowledge base; the owner decides whether to keep the files outside the repo.
- **Boundary:** one commit after lint and the full suite.

### D-078 — Visual Redesign on the SWD Base: Direction for a Final-Touch Skill (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner judged the current deck look poor (default white master, Arial everywhere, small grey chart text, an all-caps label over peach callouts, a thick accent bar on the recommendation line) and asked for a plan that makes decks both excellent at communication and professional to look at. A first proposal (`50_evals/reports/2026-11-05_p7-visual-polish-proposal.md`) recommended only small touches; the owner asked to present ideas before building and to study professional design systems and design skills on GitHub. The revised plan, presented in chat, treats the look as a redesign of the visual system rather than a polish of the old one. The owner accepted all four recommendations ("Đồng ý với khuyến nghị") and added a binding priority.
- **Decision:**
  1. **SWD first, then aesthetics.** Every rule built from SWD stays in force and outranks any design source: takeaway titles, the focal-versus-grey emphasis, Color Tie, two-tier highlights, `D-058`/`D-059` boxes, reading notes, big-number tiles, key slides. The redesign changes how these look, never whether or where they apply. A design source that contradicts them is logged in `CONFLICTS.md` and SWD is kept.
  2. **Direction study:** three aesthetic directions are mocked up on the same five benchmark slides and rendered in PowerPoint: an editorial, calm direction with one bold moment (recommended), a corporate direction in the IBM/consulting family, and a bold Swiss-minimal direction. The owner picks one as the default.
  3. **Typeface:** Aptos (the Microsoft 365 default) becomes the candidate default face, with Arial as the fallback where Aptos is missing. Checked on this machine: full Vietnamese coverage and tabular figures; its x-height is about 8 % smaller than Arial's, so the type scale is re-tuned rather than copied.
  4. **Final-touch scope:** the finishing step may change style and layout parameters only; it never changes words, numbers, the choice of emphasised series or spans, or a slide's layout type. The validator and the content digest guard this.
  5. **Form:** a new skill, `deck-finisher`, run after content is approved at G4, backed by a written design system (`DESIGN.md` plus a token file) and a generated PowerPoint template (master, layouts, theme fonts and colours). The colour kits of `D-030` remain as colour variants inside the design system.
- **Boundary:** nothing is built until the owner picks a direction and approves a rewritten proposal; the earlier minimal recommendation in the 2026-11-05 proposal is superseded. Sources used are registered as `SRC-SEC-*` (ideas only).

### D-079 — Direction A (Editorial, Calm, One Bold Moment) Becomes the Default Look (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** Under `D-078` §2 three directions were mocked up on the same five coffee-benchmark slides and rendered in PowerPoint: A editorial and calm with one bold moment, B corporate (dark title block, commentary rail, tinted recommendation band), C bold Swiss minimal (black rules, larger titles, no fills). Data colours, Color Tie spans, words and numbers were identical in all three. A adds the fewest elements and leaves the data as the strongest thing on each slide; B adds blocks and fills; C's black rules compete with the marks. The owner picked "A: Editorial".
- **Decision:** Direction A is the default visual direction for the design system and the `deck-finisher` skill. Its mocked traits are the starting point: Aptos (Aptos Display for titles), near-black ink and a darker muted tone instead of mid-grey text, a larger and clearer type scale, no full-width rule under the title, no all-caps label on callouts, annotation cards without fill under a hairline, a lighter callout fill, a hairline instead of the thick accent bar on the recommendation line, a quiet title slide with one short accent stroke, and the divider's large section number as the deck's bold moment.
- **Boundary:** `D-078` §1 still governs: SWD rules and emphasis are unchanged. The mock-up's footer grey (`#7A8392`, 3.8:1) fails the 4.5:1 floor and is dropped; small text uses the muted tone. The full design system (tokens, chart style, components, moments) and the `deck-finisher` design go to a rewritten proposal for approval before any build.

### D-080 — Editorial Design System and `deck-finisher`: Round-3 Rulings and Build Approval (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The rewritten proposal (`50_evals/reports/2026-11-05_p7-visual-polish-proposal.md`) turned direction A (`D-079`) into a design system (colour tokens, five type roles per delivery mode, a 0.05 in spacing unit on a twelve-column grid, quiet components, chart chrome, moments), a generated PowerPoint template, a `deck-finisher` skill guarded by a content digest, new checks, and a seven-step build plan. It asked four questions; the owner answered "Duyệt theo khuyến nghị".
- **Decision:**
  1. **Proposal approved as written**, including the token values, the type-role table (standalone 24/16/12/10.5/9 pt, live 28/20/16/13.5/12 pt), the component and moment treatments, the template, the finisher's allowed fields and its content-digest guard, the checks in §7 and the build plan in §9.
  2. **`CONF-015`:** one short accent stroke on the title slide only; dividers and the closing key slide stand apart through the dark background (`D-063`) and get no extra mark.
  3. **Finisher position:** after `deck-reviewer` passes the content checks (agent G4) and before the owner's human G4.
  4. **Font fallback:** Aptos and Aptos Display by default; `deckctl doctor` warns when Aptos is missing and the user may choose Arial in the brief; LibreOffice-pinned benchmarks stay on Arial (`D-044`), with one PowerPoint-rendered showcase deck in the Editorial default.
  5. **No details from directions B or C in v1**; revisit after the owner has seen one complete deck in the Editorial look.
- **Boundary:** the type-role table amends the sizes of `D-029`/`PRIN-DSN-008` once built (recorded with step 1); `D-078` §1 still governs. Each build step is its own commit after the owner approves it; step 1 shows a PowerPoint render of the coffee deck before any further step.

### D-081 — Editorial Step 1: Design Tokens, Type Roles and Text Colours (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** Step 1 of the `D-080` build plan. The owner saw the coffee deck rendered in PowerPoint before and after and approved it ("Duyệt bước 1"). Two side effects were shown: diagram box labels drop from 15 pt to 12 pt, because a decision flow overflowed the body by 0.09 in at 16 pt; and PowerPoint thins the month axis on the paired-views slide once chart text is larger. Both go to step 2.
- **Decision:**
  1. **Tokens:** `30_design/contracts/design_tokens.yaml` holds the Editorial system (fonts, `ink`, `ink_muted`, `chart_text`, `hairline`, five type roles per delivery mode, slot-to-role map, tile number size, spacing); `design_system.md` explains it.
  2. **Field:** `deck_meta.design_system: editorial | classic`. Absent means `classic`, so earlier specs and the LibreOffice-pinned benchmarks render unchanged. New decks use `editorial` once the skills are updated (step 6).
  3. **Type sizes amend `D-029` / `PRIN-DSN-008` for Editorial decks:** standalone 24 / 16 / 12 / 10.5 / 9 pt and live 28 / 20 / 16 / 13.5 / 12 pt (title, headline, body, chart text, small); still at most five sizes per slide with steps of at least 1.5 pt, above the `D-026` floors. Diagram box labels take the body role and diagram descriptions the chart role. Classic decks keep the older table.
  4. **Fonts and colours:** Aptos for text and Aptos Display for titles unless the brief names a brand face; Aptos and Aptos Display join the faces verified for Vietnamese. Text colours come from `ink` and `ink_muted` on a render copy; data colours stay the kit's and digests stay on the original spec.
- **Boundary:** chrome (callout label, header rule, recommendation bar, chart tick colour) is step 2; the `PRIN-DSN-008` card text is revised in step 7. Suite 100/100 ×5, lint 79/79, negative 72/72, regression 176/176, sync 0 drift.

### D-082 — Editorial Step 2: Components and Chart Chrome (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** Step 2 of the `D-080` build plan, plus the month-axis side effect of `D-081`. The owner saw the coffee deck in PowerPoint (classic beside Editorial) and the HTML deck, and approved ("Duyệt bước 2").
- **Decision (Editorial decks only; classic decks unchanged):**
  1. **Header:** no rule under the subtitle; space separates the header from the body.
  2. **Context cards:** annotation cards and `implication` callouts lose their fill and sit under a 0.75 pt `hairline`, text flush left.
  3. **Focal callout:** fill is the kit shade lightened to about 1.12:1 on white (still above the 1.1:1 floor of `ANTI-DSN-002`); label "Implication and action" in sentence case at body size (Vietnamese keeps "Khuyến nghị trọng tâm").
  4. **Recommendation line (`D-076`):** a 0.75 pt hairline across the body above it replaces the thick accent bar.
  5. **Chart ticks:** `chart_text` in PowerPoint; the HTML deck keeps `ink_muted` for now.
  6. **Category-label fit:** the Arial width estimate is scaled by the design system face's `width_factor` (Aptos 0.93, measured), so a twelve-month axis keeps every label when it fits; brand faces keep the Arial estimate.
- **Boundary:** swimlane boxes keep their column width (`D-071`), so their 12 pt labels look sparse; revisit with the moments step if the owner asks. Suite 100/100 ×5, lint 79/79, negative 72/72, regression 180/180, sync 0 drift.

### D-083 — Editorial Step 3: Moments (Title Slide, Divider) and Aptos-Aware Header Heights (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** Step 3 of the `D-080` build plan. The owner saw PowerPoint renders of the title slide, a divider, an executive summary, big-number tiles, a closing key slide and a paired-views slide (English standalone and Vietnamese live decks) and approved ("Duyệt bước 3"). The first render showed a large gap under one-line titles in live Vietnamese decks: header heights were estimated with Arial widths at the larger Editorial sizes. That was fixed before approval.
- **Decision (Editorial decks only; classic decks unchanged):**
  1. **Title slide:** title in Aptos Display at 1.5 x the takeaway-title size; one short accent stroke (0.90 x 0.06 in, kit focal colour) above it, the deck's only mark (`CONF-015`, `D-080` §2); no rule; audience line at 18 / 22 pt; date and presenter at 6.35 in, joined by an em space.
  2. **Divider:** section number at 5.5 x the takeaway-title size in the lifted tint; title at 1.35 x (`D-063` colours unchanged).
  3. **Closing key slide and tiles:** colours per `D-063` / `D-064`, sizes from the type roles; no extra mark.
  4. **Header heights:** the takeaway title, subtitle, deck title and executive-summary rows are measured with the face's `width_factor`, so a title that fits one line in Aptos gets one line.
  5. Values live in `design_tokens.yaml` (`moments`); PowerPoint and HTML read them.
- **Boundary:** the HTML title slide is covered by markup tests, not yet by a screenshot. Suite 100/100 ×5, lint 79/79, negative 72/72, regression 184/184, sync 0 drift.

### D-084 — Refero DESIGN.md Ideas Not Adopted (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked whether three Refero "DESIGN.md" style pages (Browserbase, Ballpark, Fingerprint on styles.refero.design) offer palette or design ideas that fit SWD. Four ideas were mocked up on Editorial decks and rendered in PowerPoint: warm neutrals for the orange kit, a text-safe focal shade (#B14D02, 4.5:1) for the callout label, big-number tiles without cards, and an accent-area budget (measured 0-9.3 % per slide; the highest values are SWD focal data). The owner saw no clear improvement and dropped all four.
- **Decision:** none of the four is adopted; the pages are not registered as a source. Editorial stays as built in `D-081`-`D-083`.

### D-085 — Knowledge Intake: "61 Dataviz Caveats" and the Strip Plot (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner uploaded Yan Holtz's "61 Dataviz Caveats" (data-to-viz.com, © 2024, "free to share", no open licence for derived work) and a note proposing a jittered strip plot (1D scatter) for showing where one item sits in a distribution. All 61 caveats were compared with the accepted cards; most are covered, maps are deferred (`D-052`), and a few are out of scope for slides. The owner answered round 1.
- **Decision:**
  1. **Source:** register as `SRC-SEC-022`; raw PDF in `10_sources/raw/` (gitignored); paraphrased note only, no figures copied.
  2. **New `proposed` cards:** `ANTI-VIS-005` (time axes that misstate time: uneven intervals drawn evenly, date ticks without the year, a window chosen to flatter) and `PAT-VIS-013` (strip plot for one item's place in a distribution, including showing points or `n` when group means are compared and naming what an error bar is).
  3. **Strip plot design:** the SWD version (grey dots, one labelled focal dot, optional labelled median, rows share one axis, fixed jitter, no region colours, no legend, Tier 2 with a reading aid), plus an optional very light grey quintile band layer allowed only when the title names a fifth of the distribution.
  4. **`PAT-VIS-010` revised:** square plot area when both axes share a unit; smaller, lighter dots when points pile up.
  5. **Not taken in:** Simpson's paradox check, moiré, histogram bins, z-order, UpSet, linked tooltips, heatmap clustering, all map caveats (`D-052`).
  6. **Conflict:** `CONF-019` ruled for SWD (grey plus one accent stays the default for groups).
- **Boundary:** cards stay unbound in the skills until accepted. The strip plot build (schema, validator, both renderers, `PAT-VIS-003` row, `PRIN-VIS-007` tier, two skills) waits for an approved PowerPoint-rendered mock-up.

### D-086 — Strip Plot: Mock-Up Rulings and Build Approval (2026-11-05)
- **Status:** Accepted
- **Context & Trade-off:** The owner saw four PowerPoint-rendered slides (`50_evals/reports/2026-11-05_p7-strip-plot-proposal.md`): today's connected dot plot against the median, and strip plots A (no band), B (one band over the fifth the title names) and C (alternating bands). Only B lets the audience check a "top fifth" title by eye.
- **Decision:**
  1. **Build the strip plot** as `chart_family: strip_plot` for the "place among many" job.
  2. **Bands:** only the band the title names (option B), very light grey, named once; `PAT-VIS-013` §3 revised (no alternating bands).
  3. **Labels:** the focal value and rank sit in an aligned column at the right edge of the plot, not beside the dot.
  4. **Scope:** schema, validator (`PAT-VIS-013` §4), PowerPoint and HTML renderers, one benchmark slide, tests; dots packed deterministically (beeswarm), the focal dot on the row's centre line.
- **Boundary:** `PAT-VIS-013` stays `proposed` and unbound in the skills until the owner accepts it; the skill text is updated only then.

### D-087 — `PAT-VIS-013` and `ANTI-VIS-005` Accepted (2026-11-06)
- **Status:** Accepted
- **Context & Trade-off:** After the strip plot was built and shown in PowerPoint (`D-086`, `b12c2b5`), the owner accepted both `proposed` cards from the `SRC-SEC-022` intake ("Accept cả hai").
- **Decision:**
  1. `PAT-VIS-013` (strip plot) and `ANTI-VIS-005` (time axes that misstate time) are `accepted` and bound in `deck-visual-planner` and `deck-builder`.
  2. `PAT-VIS-003` gets a Distribution / place-among-many row with `strip_plot` as the default form; `PRIN-VIS-007` lists the strip plot in Tier 2.
  3. `ANTI-VIS-005` checks built as warnings: years with unequal gaps on a line, column or vertical stacked chart unless `time_spacing_reason` is given; month or day ticks with no year anywhere on the panel's ticks or titles. The window check stays a `G3` record.
  4. Glossary term Strip Plot.

### D-088 — McKinsey "Chart of the Week": Equal-Change Line and Side Totals (2026-11-06)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked which chart forms on McKinsey's "Chart of the Week" page are worth adding. Nine charts were read; most forms are covered or conflict with SWD. Two devices were mocked up and rendered in PowerPoint (`50_evals/reports/2026-11-06_p7-mckinsey-chart-ideas-proposal.md`); the owner chose every recommendation.
- **Decision:**
  1. **Equal-change line:** `reference_lines` on a `scatter_plot` gains `axis: diagonal` (y = x), a dashed grey line behind the dots with a short muted name; only when both axes have the same range and number format; section names work as before. `PAT-VIS-010` revised.
  2. **Side totals on an answer-scale bar:** `stack_mode: diverging` panels gain `side_totals: brackets` (default off): a thin grey bracket under each side of each bar with the side's total in the side's text colour; totals are computed from the plotted segments, the neutral answer excluded. `PAT-VIS-004` revised. The Vietnamese benchmark's answer-scale slide uses it.
  3. **Source:** `SRC-SEC-023` registered (ideas only; nothing copied).
  4. **Backlog, not built:** a bar chart with a side column of changes; a total column beside a breakdown column of one part.

### D-089 — Editorial Step 4: Generated PowerPoint Template and `doctor` Font Check (2026-11-06)
- **Status:** Accepted
- **Context & Trade-off:** Step 4 of the `D-080` build plan (proposal §5). The renderer's own slides set every font and colour explicitly, so a template changes nothing they show (checked: the coffee deck rendered in PowerPoint with and without it differs only by anti-aliasing). Its value is for the person who edits the deck: the owner saw PowerPoint renders of a slide added by hand, default template (Calibri, Office palette, centred two-line title) against the Editorial one (Aptos, the kit's colours), and approved ("Duyệt bước 4").
- **Decision (Editorial decks only; classic decks keep the default template):**
  1. **Generated, not stored:** `apply_editorial_template` rewrites python-pptx's default theme and layouts at build time; no binary template is committed.
  2. **Theme:** headings Aptos Display, body Aptos (a brand face replaces them); dk1 `ink`, dk2 `ink_muted`, lt2 the card fill; accent 1-6 the kit's focal, tier 2, comparison, comparison tier 2, context grey and hairline; links text-safe focal.
  3. **Layouts:** Title, Content, Section Divider, Closing, in that order, each the title-only layout; the title slide, dividers and the last main slide use theirs.
  4. **`deckctl doctor`:** warns when Aptos is found neither in system or user fonts nor in Microsoft 365's cloud-font cache.
- **Boundary:** Suite 100/100 ×5, lint 81/81, negative 74/74, regression 193/193, sync 0 drift.

### D-090 — Editorial Step 5: Design Checks and the Content Digest (2026-11-07)
- **Status:** Accepted
- **Context & Trade-off:** Step 5 of the `D-080` build plan (proposal §7). The checks change nothing a deck shows; they guard the Editorial look against brand overrides, the coming finish pass and renderer regressions. A prototype ran on the coffee deck rendered in PowerPoint: the classic build broke the colour, size, capitals-label, side-bar and type-family checks, the Editorial build passed. The owner approved four recommendations ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Scope:** `design_qa.py` checks the compiled `.pptx` only when `deck_meta.design_system` names a system; classic decks and the LibreOffice-pinned benchmarks are not checked. `deckctl.py build` / `qa` and the eval suite (`PPTX.5`) run it.
  2. **Levels:** text colour is an error (an ink token including `chart_text`, the colour of a mark the spec draws, or the hue family of a data colour; neutral text in text boxes at least 4.5:1); type-role sizes, capitals card labels, filled side bars over 1 pt, card fill outside 1.1-1.3:1 and a second type family are warnings. Allowed values come from the tokens, the kit and the spec.
  3. **Content digest:** `spec_digest.content_digest` hashes the spec without `finish` blocks and generated QA results; the finish pass enforces it in step 6.
  4. **Gap check (proposal §7, last-but-one row):** not built. Text-box gaps include internal margins and estimated heights, so the renderer's own Editorial deck shows box gaps of 0.04-0.26 in that are not visible gaps; a box-geometry check would only report noise. The owner moved it to step 6 as a spec check: every length the finish pass writes in a `finish` block is a multiple of the 0.05 in base unit.
- **Findings on the five benchmarks built as Editorial:** no errors; three warnings, all capitals card labels written in the specs (nurse slides 2 and 8, software slide 5).
- **Boundary:** Suite 100/100 ×5, lint 81/81, negative 74/74 (base run is classic, so the design checks are covered by six regression tests), regression 199/199, sync 0 drift.

### D-091 — Editorial Step 6: The `deck-finisher` Skill and the Finish Block (2026-11-07)
- **Status:** Accepted
- **Context & Trade-off:** Step 6 of the `D-080` build plan (proposal §6). The owner saw PowerPoint renders of two finish adjustments on the Editorial coffee deck (a balanced title break on the title slide; a process diagram 2.5 in tall at the top of its zone instead of 0.6 x the zone, centred) and approved the four recommendations ("Duyệt theo khuyến nghị").
- **Decision:**
  1. **Finish fields (v1):** a `finish` block on a slide (and on `deck_meta.title_slide`) may hold only `title_break_after` (break the title after word n; words unchanged), `diagram_height_in` (diagram drawn at the top of its zone), `chart_height_in` (single-panel chart slides) and `side_card_cols` (3 or 4 of 12 columns on `one_sided_*` layouts). Lengths are multiples of the 0.05 in base unit (the gap check moved here by `D-090`). Title-slide and divider variants are not offered: none exist.
  2. **Guard:** the finisher records `content_digest` in `g4_review_audit.finish.content_digest` before it edits; `validate_spec.py` reports an error when the spec's content digest no longer matches.
  3. **Authority:** the finisher applies its adjustments itself and lists each one, with a before/after board, in the "Finish" section of `review_report_g4.md`; the owner can reject any of them at human G4.
  4. **Benchmarks:** no `finish` blocks in the five classic benchmarks; regression tests cover the fields, and the step-7 showcase deck shows them.
  5. **Place in the pipeline:** after the agent review passes G4 and before the owner's human G4. A problem that needs a content change goes back to `deck-builder`.

### D-092 — Editorial Step 7: Cards, Glossary, Editorial Default for New Decks and a Showcase Deck (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** The last step of the `D-080` build plan (proposal §8-§9). The owner saw the coffee deck rendered in PowerPoint as a new deck looks today (classic) beside the step-7 default (Editorial plus a finish pass: a balanced title-slide break and a three-column side card), and approved the four recommendations ("Duyệt theo khuyến nghị"). A finish that drew the process diagram at 2.5 in on the coffee deck left half the slide empty and is not used in the showcase.
- **Decision:**
  1. **Cards:** `PRIN-DSN-010` (one written design system; chrome quieter than the data; origin supplementary, `SRC-SEC-018`-`021` under SWD) is created and accepted at once, bound in `deck-builder`, `deck-finisher` and `deck-reviewer`. `PRIN-DSN-008` carries the Editorial role table (`D-081` §3) and sentence-case card labels in every language for Editorial decks; `ANTI-DSN-002` gains the side-bar and capitals-label checks (warnings in `design_qa.py`, `D-090`).
  2. **Glossary:** Design System, Design Layer, Finish Pass.
  3. **Default for new decks:** the skills write `deck_meta.design_system: editorial`; Aptos and Aptos Display unless the brief names a brand face or Arial. The schema default stays `classic` when the field is absent, so earlier specs and the five LibreOffice-pinned benchmarks do not change (`D-044`, `D-080` §4).
  4. **Fonts at G1:** `deck-context-griller` asks about Arial only when the deck will be opened or presented on computers other than the author's; the orchestrator's scope notice names Aptos with Arial as the fallback.
  5. **Showcase deck:** `50_evals/runs/showcase_en_coffee_editorial/`, a copy of the coffee benchmark with `design_system: editorial` and `finish` blocks (title-slide break after word 5; `side_card_cols: 3` on slide 1), with committed PowerPoint renders. It is not a LibreOffice-pinned benchmark; the eval suite validates its spec, the content digest and the design checks.
- **Boundary:** the Editorial build plan is complete. Open small items stay in the backlog: HTML chart ticks in `chart_text`, sparse swimlane boxes, `chart_height_in` in the HTML deck, finish blocks in Pillow previews.

### D-093 — The Quickstart Example Builds as Editorial (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** `D-092` made Editorial the default for new decks, but the bundled quickstart example (built by `deckctl.py smoke` and by the installer) still rendered `classic`, so a first run showed a look the skills no longer produce. Switching changes what a fresh install renders; on a machine without Aptos the deck falls back to the renderer's font substitute.
- **Decision:** `40_plugin/examples/quickstart/artifacts/slide_spec.yaml` sets `deck_meta.design_system: editorial`. Content, colour kit and layouts are unchanged. The owner saw both slides rendered in PowerPoint, classic beside Editorial, before approval.
- **Boundary:** smoke passes with PowerPoint renders and 0 typography or HTML findings; suite 100/100 ×6, lint 7 skills 82/82, negative 74/74, regression 205/205, sync 0 drift, audit 0 findings. The smoke's existing title-slide warning (`D-075`) is unchanged.

### D-094 — Swimlane Boxes Fill at Least 60% of Their Column (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** swimlane boxes were sized from the label type (`2.6 × label/20` in wide), so Editorial's 12 pt diagram labels (`D-080`) gave small boxes with wide empty gaps between columns (`D-082` boundary). Wider boxes close the gaps but leave more air around 12 pt text inside each box; at 70% of the column that air outweighed the gain.
- **Decision:** `diagrams.build_swimlane` keeps each box at least `SWIM_BOX_SHARE` (0.6) of its column wide, still leaving `FLOW_GAP_MIN` between columns, and at least 45% of the lane tall. Type sizes are unchanged. Classic decks barely move, since their larger labels already gave wide boxes. The owner compared PowerPoint renders (before, 60%, 70%) for Editorial and classic and chose 60%.
- **Boundary:** only swimlanes change; a larger Editorial `diagram_label` size would touch every diagram type and was not tried. Rebuilt `showcase_en_coffee_editorial` and `bench_en_coffee_two_tier` (only the swimlane slide changes). Suite 100/100 ×6, lint 7 skills 82/82, negative 74/74, regression 208/208.

### D-095 — Side Column of Changes Beside Horizontal Bars; Total-and-Breakdown Column Declined (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** The two `SRC-SEC-023` backlog ideas (`D-088` §4) were mocked up in PowerPoint on the showcase deck's roles slide, each beside the form the suite uses today. The owner ruled "A xây, B bỏ". **Side column (A):** against the connected dot plot of plan and forecast, the 0-500 axis squeezed the 22-person shortfall into a faint slope and the three small roles' labels crowded each other; bars with a column of gaps read each role's distance from plan at once, at the cost of the plan level. **Total beside a breakdown (B):** the column broke down only the smaller part (8 of 30) and added nothing the waterfall (`D-067`) does not already show.
- **Decision:**
  1. **Built:** `side_column` on `horizontal_bar_chart` (one series): `title` plus one `data_points` entry per category with a signed `value` and a traced `source_cell_ref` (a gap computed from two cells uses `aggregation: diff`). A header above the first row and one right-aligned value per row at the chart's right edge, a true minus, an explicit plus, a bare zero. A row takes its bar's colour and goes bold when the bar is the focal mark; other rows stay in the chart-text neutral.
  2. **Checks (validator):** errors for a non-horizontal-bar panel, more than one series, a missing title, categories not matching the axis exactly once, a non-numeric value, and an untraceable or mismatching source cell; a warning above eight rows.
  3. **Renderers:** PowerPoint, HTML and the Pillow fallback share `side_column_model`; the column takes its own strip beyond the bars' value labels.
  4. **Declined:** the total column beside a breakdown column of one part (`SRC-SEC-023` "The US permitting mix"); the backlog idea is closed.
  5. **Cards and skill:** `PAT-VIS-004` revised; `deck-builder` lists the field; glossary term Side Column.
- **Boundary:** the showcase deck's slide 3 right panel now uses the column (its content digest re-recorded); `bench_en_coffee_two_tier` keeps the slopegraph, so slopegraph coverage stays. Awaiting the owner's approval of the rebuilt showcase slide 3 render before commit.

### D-096 — Panel Findings on the Vietnamese Paired Slide and in the Pillow Previews (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** Two "Later" items left from `D-075`. Only the coffee deck's paired slide carried panel findings, so the Vietnamese rules (headline up to 15 syllables, no panel text in a live deck) had no benchmark, and the Pillow previews drew findings only on evidence columns. The owner compared PowerPoint renders of the Vietnamese kitchen benchmark's paired slide before and after and approved ("duyệt").
- **Decision:**
  1. **Vietnamese benchmark:** `bench_vi_bep_giao_do_an` slide 3 gives each panel a headline ("Hai đỉnh trễ gấp 5–8 lần giờ thấp điểm"; "Hoàn tiền chiếm phần lớn trong 1,8 tỷ đồng"). The left panel's card moved into its headline, since a card may not repeat a panel that has one (`D-075`); no new number was introduced. The deck is live, so panel text is left out.
  2. **Pillow previews:** on paired slides each panel's headline stands above its chart, with its short text in standalone and hybrid decks only; the chart takes the remaining height.
- **Boundary:** only slide 3 of the Vietnamese benchmark changes (LibreOffice renders stay the committed ones, `D-044`). Charts on that slide are shorter by the finding's height. Suite 100/100 ×6, lint 7 skills 82/82, negative 75/75, regression 212/212, sync 0 drift, audit 0 findings.

### D-097 — Side Text Level With the Focal Marks Declined (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** `SRC-SWD-006` figure 2.10 puts a bar chart's side text level with the bars it explains (structure-layout proposal item 9, "adapt, later"). A PowerPoint mock-up on the showcase's ranked-drinks slide moved the note beside the two mildly falling drinks and the recommendation card beside the two focal bars. The text sat close to its bars, but the upper right of the slide emptied while all the text gathered at the bottom, the card ended up far from the title, and the two blocks were about 0.1 in apart. Building it also needs an anchor on the recommendation card (only notes have one), and it only works when a note names a single bar. The owner saw the before/after renders and ruled "Bỏ".
- **Decision:** Not built. Side text keeps its place at the top of the side column on one-sided slides. `SRC-SWD-006` figure 2.10 stays as a reference, not a rule.
- **Boundary:** no code or deck changes; the backlog item is closed as declined.

### D-098 — Public Repository From a Clean Export, One-Command Publishing (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** `D-014` says to clone outside Dropbox when publishing, but a clone carries the whole history, and the history holds what `D-018` keeps private: `10_sources/notes/`, dated handoffs (machine paths, session metadata) and the SWD-derived case studies retired by `D-017`. Rewriting history with a filter is hard to verify. The owner also wants one action in the Dropbox folder to update the public copy, never the same edit made by hand in several places.
- **Decision:** This decision replaces the clone clause of `D-014`.
  - The Dropbox working copy stays the only place where work happens. It is private and keeps its full history, notes, raw sources and handoffs.
  - The public repository lives in `C:\GitHub Projects\data-story-slide-deck` (GitHub `trongtrd/data-story-slide-deck`; the plugin takes the same name). It only ever receives the output of `export_public_tree.py`, and its history starts fresh with one initial commit. Nothing is pushed from the working copy.
  - Sync is one-way and needs one command run from the working copy. The command audits the copy (with the raw-source overlap check), exports, mirrors the result into the public clone (keeping its `.git`), and commits there. Pushing needs an explicit flag.
  - Public commits use the owner's name with the GitHub noreply address, never a personal email.
  - Commits carry no AI co-author trailer, so no AI tool or vendor appears among the GitHub Contributors (extends `D-042`). Hooks in both repositories enforce this.
  - The repository starts private and becomes public only with the owner's separate authorization.
- **Boundary:** this decision does not authorize creating the repository, pushing, changing its visibility or installing into a real home; each still needs its own approval.

### D-099 — Project and Plugin Renamed to Data Story Slide Deck (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** The public repository is `data-story-slide-deck` (`D-098`). Keeping `presentation-ai` as the plugin name would show users two names. The phrase "storytelling with data" is the SWD book title and brand, so the name avoids it (`NOTICE` carries the non-endorsement disclaimer).
- **Decision:** The project and plugin are renamed everywhere they are currently in use. The display name is `Data Story Slide Deck`, and the plugin and marketplace name is `data-story-slide-deck`. The install home is `~/.data-story-slide-deck`, with the managed-folder marker `.data-story-slide-deck-managed`. Environment variables use the `DATA_STORY_SLIDE_DECK_` prefix (`_HOME`, `_RENDERER`, `_SOFFICE`, `_BROWSER`, `_FONT`, `_FONT_BOLD`, `_REEXEC`). The schema `$id` uses the host `data-story-slide-deck.local`. This entry authorizes the `AGENTS.md` mission line edit.
- **Boundary:** records stay as written: dated reports, handoffs, earlier decisions, private source notes, and paths of existing private workspaces (`Documents/Presentation-AI-pilots/`, `Presentation-AI-tests/`). The Dropbox working-copy folder keeps its name. Existing installs under `~/.presentation-ai` are not migrated or touched; the owner removes them with the old installer when convenient.

### D-100 — D-024 Spot-Check of the Re-Cast Cards Closed (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** `D-024` kept 25 re-cast cards `accepted` on condition that the owner spot-checks them before release. Each card was compared section by section before and after the re-cast commit. In the 21 non-example cards, every edit in Statement, Agent Application and Testable Checks only swaps nouns inside "e.g." examples; the rule logic is unchanged. The four worked examples (`EX-001`..`EX-004`) were rewritten with the same sections and the same number of Testable Checks. Three meaning-level shifts were put to the owner: `EX-002` shades the crossover delta only after Skyline overtakes Harbor; `EX-003` uses the current colour-role names (`focal_primary_tier1`, `focal_secondary_tier2`) and the 6/2/2 tier split of the new data; `EX-004` checks that the title states what the peaks mean for the managers' decision (in line with `ANTI-TTL-001`), not a single operational action.
- **Decision:** The owner accepted all three. The spot-check is complete; all 25 cards stay `accepted` with their `revised:` line, and no card returns to `draft`.
- **Boundary:** no card text changes.

### D-101 — Dated Reports Stay Out of the Public Tree; First Release Candidate Authorized (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** `50_evals/reports/` holds 29 dated design proposals and platform test reports. They are internal process records like the handoffs `D-018` already excludes. They name the private pilot workspace and archive folders, and they have little value for users. The suite's own report files are what users need.
- **Decision:** `export_public_tree.py` leaves out `50_evals/reports/YYYY-MM-DD_*.md`; `latest_eval_report.md` and `eval_summary.json` stay public, and links to dated reports become plain text. The owner also authorized four steps: this exclusion, tag `v0.1.0-rc1` pushed to GitHub, the switch of `trongtrd/data-story-slide-deck` to public, and a GitHub pre-release `v0.1.0-rc1` with repository topics.
- **Boundary:** the reports stay tracked in the private working copy. Before the switch to public, the public repository's history was restarted as one commit from this export (force push, authorized by the owner), so the excluded reports are not in its history either.

### D-102 — README Layout for First-Time Readers; the Tested/Untested Table Moves to the Plugin README (2026-11-08)
- **Status:** Accepted
- **Context & Trade-off:** The root README was accurate but opened with a dense paragraph and a notice for AI agents, showed the gallery on the third screen, and had a gallery table with an empty header row on GitHub. The owner wanted a page that is easier to read, more professional and more visual, in the manner of `linear-writing`, `english-journalism` and `vcci-brand-identity`. Their decorative AI-made hero art does not suit a project about honest data, and their long install walk-throughs belong in `40_plugin/README.md`. Moving the tested/untested table out of the root makes the root shorter but risks hiding what is untested.
- **Decision:**
  - The root README opens with a real benchmark slide (`slide_03` of the Editorial showcase) as hero, one bold value sentence, three badges (CI, release, licence), one short paragraph, a pre-release note and a row of quick links. No illustration is generated and no new asset folder is created.
  - Sections, in order: Quickstart (with a sample prompt), What you get, Gallery (an HTML table of six renders, two columns), How it works (a Mermaid gate diagram with a gate/file table as its text fallback), Is this for you?, Evaluation, Repository structure, License and attribution.
  - The "Status and limitations" section leaves the root. A `[!NOTE]` pre-release note near the top names every untested item and links to the full table, which now lives in `40_plugin/README.md` under "Status and limitations". The Quickstart keeps its inline caveat on the Claude Code install. Details of the three agent runs are in `50_evals/README.md`.
  - The README never implies endorsement by storytelling with data (`D-099`, `NOTICE`).
- **Boundary:** whenever the table changes (after any platform check, and at `v0.1.0`), the note and the table are updated together, and the note must keep naming every untested item. No new top-level folder (`AGENTS.md` §5). Each push to the public repository still needs the owner's authorization.

### D-103 — Source Conflicts Card Proposed; CyberPPT Registered as SRC-SEC-024 (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** A survey of CyberPPT and oh-my-ppt for ideas found one real gap: `PRIN-AI-003` forbids invented numbers but is silent when two of the user's inputs disagree. CyberPPT's rule (keep both values, trace each, explain the gap, then propose how to show it) fits. The rest of CyberPPT (image blueprints, dense consulting pages, eight fixed styles) conflicts with the native-chart and white-space choices of `D-078`; oh-my-ppt is an app, and only its checklist and chart-gate ideas may be compared later.
- **Decision:** Register `SRC-SEC-024` (secondary, MIT, ideas only). The owner approved the draft card `PRIN-AI-004` (inputs that disagree: keep both figures, the owner chooses, one value on the slide with the other in a note). It stays `proposed`, so it is not compiled into `40_plugin/skills/` yet.
- **Boundary:** accepting the card and binding it to `deck-context-griller` (G1) is a separate step with its own owner approval and its own suite run. Backlog ideas only: two candidate storylines at G2, and a P0/P1/P2 comparison of oh-my-ppt's layout checklist with `design_qa.py`.

### D-104 — Template Study: Three Layout Families for Text and Image Slides; No Template Mode (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked how slides whose content is text or images (not charts) should be laid out, and whether a theme/template mode belongs in this plugin or in a separate one. A read-only study of three commercial template folders from the owner's own collection (`SRC-SEC-025` to `SRC-SEC-027`; no licence file in any folder, so ideas only) found 15 layout families. Three fit the design system if every image is evidence and the takeaway title stays at the top left: an evidence image in half or two-thirds of the slide (P4), an equal-size grid of two to four captioned images with at most one focal panel (P5), and a traced quotation slide (P6). The rest either exist already (numbered points, process lines, big-number tiles) or conflict with `D-075` §8, `CONF-013`, `ANTI-DSN-002`, `CONF-015` and `PRIN-DSN-010` (prose columns, icons, cards over photos, device frames, mosaics, photo backgrounds, per-slide chrome). The owner approved the four recommendations ("Duyệt khuyến nghị").
- **Decision:**
  1. **Mock-ups:** P4, P5 and P6 are mocked up and rendered in PowerPoint on benchmark data in a proposal report under `50_evals/reports/`, with owner-made placeholder images only.
  2. **`D-075` §8 stays:** full-text slides remain rejected. A quotation slide is a bounded exception: one to three short quotes, each traced to `inputs/` like a data point, under a takeaway title that states what the quotes prove.
  3. **No template mode and no separate plugin:** new layouts go into the existing parametric renderer and design system (`D-054`, `D-080`, `D-089`). Accepting a user-supplied brand `.potx` (master, logo, brand fonts and colours through `colour_kit: brand`) is a backlog question.
  4. **Sources:** register the three folders as `SRC-SEC-025` (`elements-mini-powerpoint`), `SRC-SEC-026` (`Pattern_Free_Presentation`) and `SRC-SEC-027` (`pro-presentation-smooth-animated`): secondary, commercial templates, ideas only, notes private.
- **Boundary:** no template file, image, font, screenshot or render enters the repository or the public tree. Building any of P4-P6 needs the owner's ruling on the proposal, then a decision entry, then the usual order (schema, validator, both renderers, regression tests, one benchmark slide, the suite).

### D-105 — Image and Quote Layouts: Round-2 Rulings and Build Order (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** The round-2 proposal (`50_evals/reports/2026-11-13_p7-text-image-layouts-proposal.md`) showed six PowerPoint mock-ups for slides whose evidence is an image or a quotation and asked four questions. The owner replied "Commit rồi làm tiếp vòng 2", taken as approval of the four recommendations.
- **Decision:**
  1. **Build three layout types:** `image_evidence` (one image in the primary-visual area, cards in the right third), `image_grid` (two or three panels in a row with cards in the bottom strip, four as a 2 x 2 grid with cards beside), `quote_evidence` (one quote with cards beside, or two to three in columns with cards in the bottom strip). The half-and-half image layout (P4-B) is not built.
  2. **Images are fitted without cropping** (as `D-064` §2), top-left aligned in their area, inside a 0.75 pt `hairline` frame.
  3. **Quotes:** verbatim text, a required `source_ref`, speakers described by role and place, never by name unless the brief allows it; word limits per the proposal §3.3.
  4. **Build order:** `image_evidence`, then `image_grid`, then `quote_evidence`; each is its own commit after the owner sees a PowerPoint render (schema, validator, both renderers, regression tests, one benchmark slide with an owner-made image, the suite).
- **Boundary:** no template asset is used; benchmark images are made for the benchmark. Card text (`PAT-DSN-001`, `ANTI-DSN-002`) is revised with the build steps.

### D-106 — Build Step 1 of D-105: `image_evidence` (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** First build step of `D-105`. The owner saw the PowerPoint render of the new showcase appendix slide (an applicant-tracker screenshot drawn for the benchmark, fictional data that matches the source report) and approved ("Duyệt").
- **Decision:**
  1. **Contract:** `layout_type: image_evidence` and a slide-level `image_spec` (`path`, `alt_text`, `referenced_in`, `panel_title`, optional `credit`, which joins the source line).
  2. **Validator:** errors for a missing or non-PNG/JPEG image, missing `alt_text` or `panel_title`, `image_spec` on another layout, or a chart, table or diagram spec on an image slide; warnings below 150 dpi at the placed width, for speaker notes that are said to discuss the image but are empty, and when no finding or callout sits beside the image.
  3. **Renderers:** PowerPoint, HTML and Pillow previews place the image in the chart area of a one-sided slide, fitted without cropping at the top left in a 0.75 pt hairline frame, with alt text; notes stay cards.
  4. **Suite:** PPTX.2 no longer counts declared content images (`pai:side_image`, `pai:image_evidence`) as raster charts; other pictures still fail it.
  5. **Cards and skills:** `PAT-DSN-001` revised; `deck-visual-planner` and `deck-builder` name the layout.
  6. **Benchmark:** showcase appendix slide 15 with `inputs/applicant_tracker.png`; the content digest is updated.
- **Boundary:** suite 100/100 ×6, lint 82/82, negative 75/75, regression 215/215, sync 0 drift, audit 0 findings. Next: `image_grid`.

### D-107 — Build Step 2 of D-105: `image_grid` (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** Second build step of `D-105`. The owner saw the PowerPoint render of the new showcase appendix slide (three menu-board cards drawn for the benchmark) and approved ("Duyệt. Commit."). The cards in the bottom strip stay at the foot of the slide, as on other multi-panel layouts, leaving space under the captions.
- **Decision:**
  1. **Contract:** `layout_type: image_grid` and a slide-level `image_panels` list (2-4; `path`, `alt_text`, `panel_title`, `caption`, `focal`, `source_cell_ref`).
  2. **Validator:** errors for a count outside 2-4, more than one focal panel, missing fields, a caption over 12 English words or 20 Vietnamese syllables, a caption number without `source_cell_ref` or not matching the source, and `image_panels` on another layout; warnings below 150 dpi, for images that differ in shape by more than 15 %, and for a Color Tie title with no focal panel.
  3. **Renderers:** 2-3 equal panels in a row with cards in the bottom strip, 4 as a 2 x 2 grid in two-thirds with cards beside; one caption line per row; the focal caption in the text-safe focal colour, bold.
  4. **Cards and skills:** `PAT-DSN-001`, `deck-visual-planner`, `deck-builder`.
  5. **Benchmark:** showcase appendix slide 16 with three `inputs/menu_*.png`; content digest updated.
- **Boundary:** suite 100/100 ×6, lint 82/82, negative 75/75, regression 218/218, sync 0 drift, audit 0 findings. Next: `quote_evidence`.

### D-108 — Build Step 3 of D-105: `quote_evidence` (2026-11-13)
- **Status:** Accepted
- **Context & Trade-off:** Last build step of `D-105`. The proposal §3.3 left four points open; the owner accepted the four recommendations in one round.
- **Decision:**
  1. **Verbatim check:** each quote's `source_ref` names one CSV cell (`file.csv!RxCy`) or one Markdown line or heading. The fragments of `text` between ellipses (`…` or `...`) must appear in that source in order, word for word; only whitespace, quotation-mark style and the case of a fragment's first letter may differ. A mismatch is an error; a source the validator cannot read is a warning.
  2. **Focal quote and Color Tie:** a quote may be `focal` (at most one); the focal column takes a 1.5 pt focal-colour rule and a bold focal-colour group label, the others a 0.75 pt `hairline` rule. At most one `color_tie_spans` entry across all quotes on the slide may colour a phrase inside a quote; a single quote uses the span only.
  3. **Counts:** a number in `group_label` (for example "14 of 40") needs `count_ref`, resolved like `source_cell_ref`; missing or mismatched is an error.
  4. **Type and speakers:** quotes always take the headline role (16 pt standalone, 20 pt live); no step up for a single quote, so the slide keeps at most five sizes. A `speaker` that looks like a personal name (two capitalised words before the first comma) is a warning unless the brief sets `quote_speaker_names: allowed`.
  5. **Build:** schema `quotes` (`QuoteItem`) and the brief's optional `quote_speaker_names`; `quote_evidence_checks` in `validate_spec.py` (a label passes when any of its numbers matches `count_ref`); PowerPoint, HTML and Pillow renderers put the speaker right under each quote; tests `QuoteEvidence`; `PAT-DSN-001`, `deck-visual-planner`, `deck-builder`.
  6. **Benchmark:** showcase appendix slide 17 from two fictional inputs made for the benchmark (`inputs/withdrawal_reasons.csv`, `inputs/withdrawal_comments.csv`); content digest updated.
- **Boundary:** suite 100/100 ×6, lint 82/82, negative 75/75, regression 221/221, sync 0 drift, audit 0 findings. This closes `D-105`.

### D-109 — Accept PRIN-AI-004; Live README Check; Three Untracked Files (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The live README was checked on GitHub in light mode, dark mode and an emulated phone width (the README column forced to 358 px, since the browser window could not be resized). Images, badges, anchors and relative links all resolve; Mermaid follows the colour mode. On a phone the diagram shrinks to about 5 px text and GitHub's zoom and pan controls cover the G4 and Deck nodes; the gate table below it carries the same content. The owner then answered one round of four questions with the recommended answers.
- **Decision:**
  1. **`PRIN-AI-004` accepted** (83 accepted cards) and bound to `deck-context-griller`: Step 1 lists every quantity that two inputs give with different values, with both sources, periods and a likely cause; Step 2 asks which value the deck shows, with a recommendation; the grilling log records both values and the owner's choice.
  2. **README unchanged:** the Mermaid diagram stays horizontal; the gate table is its text fallback on a phone.
  3. **Untracked files:** `20_knowledge/A jittered strip plot or 1D scatter.md` deleted (its content became `PAT-VIS-013`, `D-085`, `D-086`); the two vendor checklist PDFs (`D-077`) moved out of the repository to the parent `05_TEMP` folder.
- **Boundary:** no schema or validator change; the check that the slide shows the chosen value stays with the reviewer's `G4.9` trace. Publishing this to the public repository needs the owner's authorization.

### D-110 — Figure-and-Text Pairing: SRC-SEC-028 and Four Proposed Cards (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked what Sophie Wang's post on writing a research paper teaches about pairing figures and text, and which ideas are new for the suite. Compared with the 83 accepted cards, most of its advice is covered (one idea per plot, constant colours, emphasis budget, colour scales, executive summary, native charts). Four ideas are new, and one differs from SWD: the post gives prose the job of explaining why, while on a slide the takeaway title must state the finding (`CONF-020`). The owner accepted the four recommendations in one round.
- **Decision:**
  1. **Source:** register `SRC-SEC-028` (secondary, no licence notice, ideas only); the note stays private.
  2. **Proposed cards:** `PAT-VIS-014` (write the expected visual signal at G3, check the render against it at G4), `PAT-DSN-007` (cover the title: the emphasis alone must point at the evidence), `PAT-VIS-015` (put the compared items next to each other), `PAT-DSN-008` (order panels in the order of the argument).
  3. **`PRIN-TTL-003`:** a proposed addition to the `chart_title` job, applied only after the owner approves the wording: "When the comparison is not obvious, the chart title also names what the data are compared against (plan, last year, the network median); why that comparison was chosen goes in the speaker notes."
  4. **Build order:** cards first; an `expected_signal` field in the G3 plan, a G4 check and a validator warning for clustered series that do not match the title's comparison are decided only after the cards are accepted.
- **Boundary:** the cards stay `proposed` and unbound in `40_plugin/skills/` until the owner accepts them in a batch review.

### D-111 — Accept the Four Figure-and-Text Cards and the PRIN-TTL-003 Wording (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner reviewed the four `proposed` cards of `D-110` and the proposed `chart_title` wording, and replied "Accept cả bốn" to a question that offered accepting the four cards together with the wording.
- **Decision:**
  1. **Accepted:** `PAT-VIS-014`, `PAT-DSN-007`, `PAT-VIS-015`, `PAT-DSN-008` (87 accepted cards).
  2. **`PRIN-TTL-003` revised:** when the comparison is not obvious, the chart title names what the data are compared against; why that comparison was chosen goes in the speaker notes.
  3. **Bindings:** `deck-visual-planner` writes an expected signal for each data slide, names the compared and grouping variables of clustered and multi-panel options, and lists panels in reading order with a role; `deck-reviewer` checks the render against the expected signal and the emphasis with the text covered (`G4.8`, `G4.6`) and the panel order; `deck-builder` keeps the G3 grouping and panel order.
  4. **Glossary:** `Expected Signal`, `Cover-the-Title Test`.
- **Boundary:** skill text only. An `expected_signal` field in `storyline.md` with a presence check, and a validator warning for clustered series that do not match the title's comparison, are backlog items that need their own ruling.

### D-112 — SRC-SEC-029 Registered; Machine Geometry Checks Proposed (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked whether `likaku/Mck-ppt-design-skill` helps the suite and chose to pursue machine geometry checks. Most of the repository is covered or conflicts with settled choices; its central lesson, that an agent must not certify its own gate, points at the self-attested `rendered_png_qa.zero_text_overlap_or_clipping` flag. Two measuring methods were tried on the benchmark decks: a width estimate from the `.pptx` gave 53 findings on approved decks, all false; text bounds read from PowerPoint gave none and caught 3/3 defects planted in a broken copy.
- **Decision:** Register `SRC-SEC-029` (secondary, Apache-2.0, ideas only, note private). Write the proposal `50_evals/reports/2026-11-25_p7-machine-geometry-checks-proposal.md`: checks TB1-TB5 from PowerPoint text bounds, the flag derived by the validator on PowerPoint renders, no estimator fallback, and a short block in two skills naming how agents cheat a gate.
- **Boundary:** nothing is built until the owner rules on the proposal; then the usual order (renderer export, checks, tests, re-render, suite, skill text).

### D-113 — Machine Geometry Checks: Rulings (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner ruled on the four questions of the `D-112` proposal, each with the recommended answer.
- **Decision:**
  1. **Measure with PowerPoint only:** TB1-TB5 (clipped text, text over text, off slide, wider than the box, title lines) from text bounds read in the Windows PowerPoint render step; no estimator fallback. With LibreOffice or no renderer the flag stays self-attested and the report says so.
  2. **Derived flag:** on PowerPoint renders the validator sets `rendered_png_qa.zero_text_overlap_or_clipping` from TB1-TB3 when the bounds file matches the current `.pptx`; the agent does not set it, and the eval suite counts it as machine-checked.
  3. **Vietnamese line breaks:** the same pass lists every line break of a `vi` deck as "last syllable | first syllable" for the reviewer; `compound_word_linebreak_safe` stays self-attested.
  4. **Gate-cheating block:** a short list at the top of `deck-orchestrator` and `deck-reviewer` of the ways an agent passes a gate without earning it.
- **Boundary:** the benchmarks other than the Editorial showcase are rendered with LibreOffice so CI compares like with like, so only the showcase run exercises the derived flag in the suite; regression tests cover TB1-TB5 with broken copies. Build order as in the proposal §6.

### D-114 — Build of D-113: Text Geometry Measured by PowerPoint (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** Build of the `D-113` rulings in the order of the proposal §6. One point is implemented differently from the wording of `D-113` item 2: the validator does not write the flag into `slide_spec.yaml` (that would change the spec and its digest after the build); it compares the flag with PowerPoint's measurement instead, fails any slide with measured clipping or overlap whatever the flag says, and counts the flag as machine-checked. The effect the owner chose holds: the flag can no longer claim what the measurement denies.
- **Decision:**
  1. **Renderer:** the Windows PowerPoint step of `render_qa_pngs.py` also reads, for every text frame, the ink box after wrapping and the text of each line, and writes `renders/text_bounds.json` (slide numbers as in the spec, values rounded to 0.1 pt, the hash of the measured `.pptx`), hashed in `render_manifest.json`. A render by any other means removes a stale bounds file.
  2. **Checks:** `text_bounds_qa.py` (TB1 clipped, TB2 text over text, TB3 off slide, TB4 wider than the frame as a warning, TB5 title lines; the `vi` line-break list), run by `deckctl.py qa` after the render.
  3. **Validator:** at `agent_review_complete`, trusted bounds (PowerPoint source, matching `.pptx` and manifest hashes) fail every slide with a TB1-TB3 error (`[G4.10 / D-113]`) and drop `rendered_png_qa.zero_text_overlap_or_clipping` from the self-attested list.
  4. **Tests:** 13 regression tests (`TextBounds`, one of them a real PowerPoint measurement of a narrowed title, skipped without PowerPoint); negative test `clipped_text_measured_by_powerpoint` (76 in the battery).
  5. **Showcase:** re-rendered with PowerPoint: 190 text frames measured, 0 errors; its self-attested flags fall from 24 to 23.
  6. **Skills:** `deck-builder` Step 5 and `deck-reviewer` Step 1 and `G4.10` name the checks; a "how agents cheat a gate" block opens `deck-orchestrator` and `deck-reviewer`. Schema description of the flag updated.
- **Boundary:** labels inside native charts, images and split Vietnamese compounds stay visual checks; LibreOffice benchmarks keep the flag self-attested. macOS PowerPoint is not measured.

### D-115 — Platform Checks: Public CI, Claude Code Clean Profile, Codex Discovery (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner authorized publishing `D-109` to `D-114` and asked for the platform checks toward `v0.1.0`. Public commit `85b6527` was pushed (409 files, audit 0 findings, noreply author); CI run 45564574443 passed on Ubuntu, Windows and macOS, including the plugin-manifest job. The showcase PNGs re-rendered for `D-114` were compared with the previous set: about 0.25 % of pixels differ, visually identical (anti-aliasing).
- **Decision:** record the results in `40_plugin/README.md` ("Status and limitations") and the root pre-release note together (`D-102`):
  1. **Claude Code, clean profile (Windows 11, Claude Code 2.1.280, throwaway `CLAUDE_CONFIG_DIR`):** `claude plugin marketplace add trongtrd/data-story-slide-deck` fails with `EPERM` while renaming the marketplace cache folder, four times in fresh profiles; a control repository (`likaku/Mck-ppt-design-skill`) adds fine, and a manual clone-and-rename of our repository succeeds at once, so the lock is held inside Claude Code's add step. Adding a local clone (`claude plugin marketplace add ./data-story-slide-deck`) and then `install` works: plugin 0.1.0 enabled, seven skills. The root Quickstart now gives this workaround. Status: Partly.
  2. **Codex (Windows 11, Codex CLI 0.162.1, throwaway `CODEX_HOME`):** marketplace add from GitHub, `codex plugin add`, plugin 0.1.0 enabled, and all seven skills in the model-visible prompt (`codex debug prompt-input`). Status: Verified.
  3. **Still open:** Claude Code install on macOS and Linux, PowerPoint on macOS, a real projector, Excel's chart-data window (owner hardware or hands).
- **Boundary:** the README changes need their own push authorization. The `EPERM` cause inside Claude Code is not diagnosed; a report to the Claude Code project is a backlog option.

### D-116 — README Lessons From SRC-SEC-029: Try Without an Agent, Why Table, Vietnamese README (2026-11-25)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked what the README of `likaku/Mck-ppt-design-skill` does well. It opens with a value line and visual proof, lets a visitor get a real file in about a minute without an agent, frames each feature as the visitor's problem and its checkable answer (including what the gate does not catch), gives concrete prompts in two languages, keeps reference material in collapsed blocks, and has a native-language README. Its own maintainer notes also show the cost of inconsistent counts; ours says 82 knowledge cards in two READMEs while 87 are accepted. The owner accepted all recommendations in one round.
- **Decision:**
  1. **Root README:** a "Try it without an agent" block (`deckctl.py smoke --keep`), a "Why this exists" table replacing "What you get", an agent-to-install table, two concrete sample prompts (English and Vietnamese), and an FAQ in a `<details>` block. The pre-release note stays open (`D-102`).
  2. **`README.vi.md`:** a short Vietnamese README (value line, try-it, install, the four gates, a Vietnamese prompt) that links to the English README for everything else. This is an owner-approved exception to the English-only rule for repository files (`D-006`); the English README stays the reference.
  3. **Counts:** fix the card count in both READMEs; a count shown to visitors is checked whenever it changes.
  4. **Demo GIF:** after `v0.1.0`, from a screen recording of a real agent session; no recreated terminal.
  5. **Social preview:** an image made from a real showcase slide, kept outside the repository; the owner uploads it in the repository settings.
- **Boundary:** no stars badge, star history or launch plan in the README; no new top-level folder. Pushing the README changes needs the owner's authorization.

### D-117 — A One-File `marketplace` Branch for Claude Code on Windows (2026-12-02)
- **Status:** Accepted
- **Context & Trade-off:** `claude plugin marketplace add` from GitHub fails on Windows with `EPERM` (`D-115`). Diagnosis on 2026-12-02 (Claude Code 2.1.280, throwaway profiles, a local smart-HTTP git server): the final rename of the freshly cloned marketplace folder fails once the repository holds more than about 160 files, whatever their content, most likely because something still holds handles inside the fresh clone; `--sparse` does not help. A marketplace repository with one file adds at once, and a `git-subdir` plugin source then installs `40_plugin` from the full repository: 3/3 runs installed plugin 0.1.0 with seven skills, and the same held for a one-file orphan branch of the full repository added as `<url>#marketplace`. The owner chose the branch over a second repository or the two-step clone workaround.
- **Decision:**
  1. **Branch:** the public repository gets an orphan branch `marketplace` holding `.claude-plugin/marketplace.json` and a short `README.md`. Its manifest is generated from `main`'s: same marketplace and plugin names, the plugin source becomes `{"source": "git-subdir", "url": <public repository>, "path": "40_plugin"}` with no ref, so it follows `main`.
  2. **Publishing:** `publish_public.py` builds the branch in the public clone (a new commit only when the manifest changes) and pushes it with `main` under `--push`. Nobody edits the branch by hand.
  3. **Install command:** Claude Code users add `https://github.com/trongtrd/data-story-slide-deck.git#marketplace`, then install `data-story-slide-deck@data-story-slide-deck` as before. `main` keeps its manifest for local clones and the `owner/repo` form; Codex is unchanged.
  4. **Order:** push the branch first, verify the GitHub install in a throwaway profile, then change the READMEs and the status table with the result.
- **Boundary:** the root cause stays in Claude Code; the draft report (`50_evals/reports/2026-12-02_claude-code-eperm-issue-draft.md`) is the owner's to send. Every push needs the owner's authorization.

### D-118 — Maintainer Feedback of 2026-12-01: Patch Scope Before `v0.1.0` (2026-12-02)
- **Status:** Accepted
- **Context & Trade-off:** An outside review (11 items, research and policy presenters) was checked against the code on 2026-12-02; all 11 hold (item 6 partly: `claim_evidence_contract.population` exists, but only as a slide-level warning for research decks, with no denominator, period or weighting per metric). Items 4, 5, 8 and 9 are bounded correctness fixes with concrete tests; items 1-3, 6-7, 10-11 need new design or real test data. Items 4 and 5 change settled rules (`D-040`, `D-043`, `PRIN-VIS-006`, `PRIN-STR-003`).
- **Decision:**
  1. **Scope:** items 4, 5, 8 and 9, and the stale Codex line in `50_evals/README.md`, land before the `v0.1.0` tag; the other items go to a `v0.2` cycle.
  2. **Primary estimate (item 4):** a non-significant estimate may take the focal tier only when the slide records `answers_primary_question: true`, its interval is drawn, and the title carries uncertainty wording (machine-checked). Every other non-significant estimate stays out of the focal tier. `PRIN-VIS-006` is revised and returns to `draft` for the owner's review; the visual planner, builder and reviewer `G4.8` change together.
  3. **Research climax (item 5):** with `objective: shared_understanding`, `climax_design` needs `principal_finding`, `applies_to` and `open_question`; `financial_or_strategic_peak` becomes optional. `decision` decks keep today's rule. The feedback's survey example joins the regression suite.
  4. **QA coverage (items 8, 9):** `deckctl.py qa` checks every output in the build manifest, live-reveal deck included, and takes `--target`; it writes `renders/qa_status.json` with `passed`, `failed` or `not_run` and a reason per check per file. Exit codes do not change. The reviewer and handoffs cite that file when saying what was checked.
  5. **Check strength (item 4):** the validator errors when a `not_significant` ledger estimate is focal without `answers_primary_question: true`, or when that flag is set without a drawn interval; missing uncertainty wording in the title is a warning (word lists misfire, as in `D-043`).
  6. **Release:** the patch ships as pre-release `v0.1.0-rc2`; the owner's hardware checks run on rc2, then `v0.1.0` is tagged.
  7. **Records:** the feedback is kept privately as `50_evals/reports/2026-12-01_maintainer-feedback.md`; the patch is planned in detail in `00_admin/BACKLOG.md`, the `v0.2` items only in outline, to be grilled when that cycle starts (items 6-7 first need a test set with revised figures and easily confused denominators).
- **Boundary:** existing benchmarks and the accepted pilot must stay valid; new fields are optional outside the cases above.

### D-119 — Batch Review of the `D-118` Card Revisions (2026-12-03)
- **Status:** Accepted
- **Context & Trade-off:** `D-118` §2-§3 changed two accepted cards. Setting them back to `draft` would have dropped them from the plugin bundle and failed the skill lint, so the revised text went to the owner as a packet (`50_evals/reports/2026-12-03_d118-card-revisions-for-review.md`, R1, R2, R2.3) while the live cards stayed accepted. The triage also corrected one fact: the validator already warned on a focal non-significant estimate.
- **Decision:** The owner accepted R1, R2 and R2.3 as drafted. `PRIN-STR-003`, `CHK-REV-001` (G2.2) and `PRIN-VIS-006` take the packet's text with `revised: 2026-12-03 (D-119)`; `deck-context-griller` records `primary_research_question` for research decks; the validator and skills change with the cards.
- **Boundary:** revising an accepted card goes through a review packet like this one, never through a `draft` status on the live card.

### D-120 — `SRC-SEC-030` Review, Round 1: Conflicts and Implementation Order (2026-12-09)
- **Status:** Accepted
- **Context & Trade-off:** hire-your-mck (`SRC-SEC-030`) was registered with four conflicts (`CONF-021`-`CONF-024`) and six `proposed` cards; the owner reviews them through `50_evals/reports/2026-12-09_src-sec-030-card-batch-review.md`. Round 1 covered the conflicts and the order of work; the cards and their open points follow in later rounds.
- **Decision:** the owner accepted all four recommendations.
  1. **Density (`CONF-021`):** keep SWD; no character-count target, and no density option is opened now.
  2. **Donut and marimekko (`CONF-022`):** keep the ban (`D-026`, `ANTI-VIS-003`); no new form.
  3. **Web research (`CONF-023`):** inputs only stays the default (`PRIN-AI-003`); source tier and publication date are added for reports the user supplies; no web data path in `v0.2`.
  4. **Corpus statistics (`CONF-024`):** heuristics only; a threshold enters a card or the validator only after it is set on our benchmarks and labelled a project heuristic.
  5. **Order:** title checks (`PAT-TTL-002`), variety warnings (`PAT-DSN-009`), numbered marks (`PAT-VIS-017`), estimates (`PAT-VIS-016`), decision audit (`PAT-STR-005`); the compile rule (`PRIN-AI-005`) lands with `v0.2` item 3.
- **Boundary:** the six cards stay `proposed` until the owner accepts them; no skill or script changes before that (`D-004`).

### D-121 — `SRC-SEC-030` Review, Round 2: Open Points in the Cards (2026-12-09)
- **Status:** Accepted
- **Context & Trade-off:** Round 2 of `50_evals/reports/2026-12-09_src-sec-030-card-batch-review.md` settled the open points inside three `proposed` cards before their acceptance. The owner accepted all four recommendations.
- **Decision:**
  1. **Decision audit scope (`PAT-STR-005`):** the audit runs for every deck with `objective: decision` and is skipped for `shared_understanding`.
  2. **Decision gates (`PAT-STR-005`):** gates go to the appendix by default; they move to the closing slide as step cards only when the owner chooses.
  3. **Sensitivity view (`PAT-VIS-016`):** a driver table on the backup slide first (value, basis, low, high, result at low and high); a tornado chart is a later step.
  4. **Untraced title number (`PAT-TTL-002`):** a warning first; raised to an error once the benchmarks and the accepted pilot show no false positives.
- **Boundary:** the cards take these choices as `proposed` text; they still need the owner's acceptance before skills or scripts change (`D-004`).

### D-122 — `SRC-SEC-030` Review, Round 3: Variety Thresholds and Marks Renderers (2026-12-09)
- **Status:** Accepted
- **Context & Trade-off:** Round 3 of `50_evals/reports/2026-12-09_src-sec-030-card-batch-review.md` settled the last open points, in `PAT-DSN-009` and `PAT-VIS-017`. The owner accepted both recommendations.
- **Decision:**
  1. **Variety thresholds (`PAT-DSN-009`):** device and layout shares are measured on the six benchmarks and the showcase first; each warning level is set a little above the highest measured value. The source's 40 % and 30 % are not used as starting values (`CONF-024`).
  2. **Marks renderers (`PAT-VIS-017`):** numbered marks and outlines are drawn by the PowerPoint and HTML renderers in the same change, as `D-074` did for event notes; the Pillow previews may keep a simpler form.
- **Boundary:** the cards stay `proposed` until the owner accepts them (`D-004`).

### D-123 — `SRC-SEC-030` Cards Accepted; Status Changes Step by Step (2026-12-09)
- **Status:** Accepted
- **Context & Trade-off:** After Rounds 1-3 (`D-120`-`D-122`) the owner reviewed the six cards of `50_evals/reports/2026-12-09_src-sec-030-card-batch-review.md`. The skill lint fails when an `accepted` card is bound in no skill, and `D-120` §5 implements the cards one at a time; changing all six to `accepted` now would either break the suite or put rules into skills before their checks exist.
- **Decision:**
  1. **Accepted:** the owner accepted `PAT-STR-005`, `PAT-VIS-016`, `PRIN-AI-005`, `PAT-TTL-002`, `PAT-DSN-009` and `PAT-VIS-017` as drafted, with the Round 2-3 choices.
  2. **Status per step:** each card keeps `status: proposed` with an acceptance note until its implementation step (`D-120` §5) lands; in that change it becomes `accepted` with `revised: <date> (D-123 accepted)`, is bound into its skills, and its validator or renderer checks arrive with tests. `PRIN-AI-005` waits for `v0.2` item 3.
- **Boundary:** the card text is settled; a change before its step lands needs the owner's review like any card edit.
- **Index:** a card joins `20_knowledge/INDEX.md` in the step that makes it `accepted`, because `INDEX.md` is copied whole into the plugin bundle, which holds accepted cards only.

### D-124 — Title Checks: No New Spec Fields Yet; Real Series Names in Scenarios After Step 5 (2026-12-10)
- **Status:** Accepted
- **Context & Trade-off:** Step 1 of `D-120` §5 (`PAT-TTL-002`, `052542b`) reads title numbers and count words from the title text. Dedicated spec fields would make the checks exact but add schema and skill work while the checks are still warnings. The benchmark scenarios declare `linked_series_or_category: focal series`, so the tie-span accent check never fires on them.
- **Decision:** the owner accepted both recommendations.
  1. **Spec fields:** no `title_numbers[]` or `count_word` field now; add them when the untraced title-number check becomes an error (`D-121` §4).
  2. **Scenario links:** the benchmark scenarios switch to real series or category names after step 5 (`PAT-STR-005`), regenerated through `build_benchmark_fixtures.py`.
- **Boundary:** no schema, skill or scenario change in this decision.

### D-125 — `PAT-DSN-009` Variety Warnings: What Counts, Thresholds and Parallel Sets (2026-12-10)
- **Status:** Accepted
- **Context & Trade-off:** `D-122` §1 sets each variety threshold a little above the highest value measured on the benchmark runs. Measured on the six runs on 2026-12-10 (content slides only, dividers, executive summaries and statements left out): each deck has 3-5 content slides; one conclusion device covers 50-100 % of them (annotation and callout together on most chart slides) with runs of up to five; one layout covers 50-100 %. A threshold above 100 % would never fire, and no run is long enough to calibrate a share on. The spec has no element for side-panel value rows and no way to declare a parallel set. The owner accepted all four recommendations.
- **Decision:**
  1. **Devices:** a slide's conclusion device is the set it carries among `annotations`, `recommendation_callout` and `recommendation_line`, or `title_only`; annotation and callout together count as one device of their own. The share check (one device on more than half, from the card's "most") and the run check (three content slides in a row, from the card) run only on decks of six or more content slides, one above the largest benchmark. Both are provisional project heuristics, untested on data until a benchmark reaches that size (`CONF-024`).
  2. **Layouts:** one `layout_type` on more than half of a deck of fifteen or more content slides (the card's size and "most"); provisional and untested on data.
  3. **Value rows:** no check until the spec has a value-row element; the card text is unchanged.
  4. **Parallel sets:** an optional `layout_spec.parallel_set` id, set by `deck-visual-planner`; three slides in a row with the same device are not warned when they share one `parallel_set`. No set is inferred from matching layouts or forms.
- **Boundary:** all checks are warnings (`D-120` §4); chart forms are never counted (`CONF-007`).

### D-126 — `PAT-DSN-009` Provenance Matches `D-125` (2026-12-10)
- **Status:** Accepted
- **Context & Trade-off:** The `PAT-DSN-009` Provenance line still said its thresholds sit a little above the highest measured benchmark value (`D-122` §1); `D-125` took them from the card's wording instead, because the benchmarks are too short. The card is accepted, so the change went through a review packet (`D-119`): `50_evals/reports/2026-12-10_pat-dsn-009-provenance-revision.md`.
- **Decision:** the owner accepted P1. The Provenance sentence now names the thresholds provisional heuristics taken from the card's wording (`D-125`); the card gets `revised: "2026-12-10 (D-123 accepted; D-126 provenance)"`.
- **Boundary:** no change to §1-§6, the validator or the skills.

### D-127 — `PAT-VIS-017` Numbered Marks: Field, Fallback and Previews (2026-12-10)
- **Status:** Accepted
- **Context & Trade-off:** Step 3 of `D-120` §5. The card proposes a `word_jobs.annotations[].marker` field holding a number and an anchor; annotations already carry `anchor_data_point` and `anchor_end_data_point` (`D-073`), so a second anchor would repeat them. The card says what happens on an unsupported chart (fall back to `PAT-VIS-012` notes) but not what happens to the numbers in the text. `D-122` §2 lets the Pillow previews keep a simpler form. The owner accepted all three recommendations.
- **Decision:**
  1. **Field:** `marker` is an integer (1-3) on an annotation; the mark's place comes from the existing `anchor_data_point` (one bar) or `anchor_data_point` to `anchor_end_data_point` (adjacent bars, drawn as an outline). An annotation with a drawn marker is never also drawn as a `PAT-VIS-012` note; it stays a text item in the side panel or strip, with the same number. The card text is unchanged.
  2. **Fallback:** where marks cannot be drawn (not a single-series vertical or horizontal bar chart, a negative value, a threshold line, or an anchor that does not resolve), the annotation loses its number in the text too, is treated as an ordinary annotation (`PAT-VIS-012` note when it qualifies, else a card), and the validator warns.
  3. **Previews:** the Pillow previews draw a numbered dot at each mark and skip the dashed outline.
- **Boundary:** all `PAT-VIS-017` checks are warnings; the marks count against the emphasis budget (`PRIN-DSN-008`), which the skills state.

### D-128 — `PAT-VIS-016` Estimates: Registry, Basis Line and Driver Table (2026-12-11)
- **Status:** Accepted
- **Context & Trade-off:** Step 4 of `D-120` §5. The card proposes a `formula` over input ids, `estimate: true`, `assumptions[]` and per-driver ranges, but not where they live in the spec, how the basis reaches the slide in this step, or how the driver table is built. The table spec already has one focal row (`PAT-VIS-006`), so a driver table needs no new renderer (`D-121` §3). No benchmark carries an estimate. The owner accepted all four recommendations.
- **Decision:**
  1. **Registry:** a deck-level `estimates[]` beside `slides`: `estimate_id`, `value`, `formula` (numbers, driver ids, + - * / and brackets, read by a parser that only does arithmetic), `drivers[]` (`driver_id`, `label`, `value`, `value_label`, `source_cell_ref` or `basis`, `range` with `low`, `high`, `basis`) and `assumptions[]`. A data point or table cell that shows an estimate names it with `estimate_id` instead of a `source_cell_ref`; the estimate's drivers carry the tracing.
  2. **Basis line:** a slide that shows an estimate carries `word_jobs.basis_line`, written by `deck-builder` and drawn like the reading note, directly above it ('Basis:' / 'Cơ sở:'); it names every driver's `value_label`. The number-card strip and the build-up slide wait for a later step.
  3. **Driver table:** an ordinary `data_table` appendix slide with `table_spec.sensitivity_for: <estimate_id>`, one row per driver (`row_id` = `driver_id`) with number columns `low`, `high`, `result_low` and `result_high`; the validator recomputes the results, checks the order by swing, the one focal row on the largest swing, and each driver's value inside its range. A tornado chart is a later step.
  4. **Level and data:** all `PAT-VIS-016` checks are warnings; tested in EN and VI only, and an estimate joins a benchmark scenario when the scenarios are revised after step 5 (`D-124` §2).
- **Boundary:** `PRIN-VIS-006` keeps model output from a study; this covers the deck's own estimates.

### D-129 — `PAT-STR-005` Decision Audit: Level, Tracing, Title Range and Gate Placement (2026-12-11)
- **Status:** Accepted
- **Context & Trade-off:** Step 5 of `D-120` §5. `D-121` §1-§2 settled the scope and the default gate placement. The card does not say how strict the checks are, how a number in the audit is traced before `slide_spec.yaml` exists, how a title is tested against the range, or how the owner's choice of the closing slide is recorded. No benchmark scenario sets `objective`, so all six runs default to `decision` and carry no audit. The owner accepted all four recommendations.
- **Decision:**
  1. **Level:** every `PAT-STR-005` check is a warning, including a missing `decision_audit` on an `objective: decision` storyline; the benchmark scenarios gain an audit in the revision of `D-124` §2.
  2. **Tracing:** every audit finding that carries a number has a `source_cell_ref` (checked against `inputs/` like the evidence ledger), a `basis` (a one-line calculation from traced inputs, which `deck-builder` later turns into an `estimates[]` entry, `D-128`) or `open_question: true`; otherwise the validator warns.
  3. **Title range:** a G2 title that states the range's `low` or `high` (within rounding) and not its `base`, without a case word ("high case", "low case", "up to", "at least"; VI "kịch bản cao", "kịch bản thấp", "tối đa", "ít nhất"), is warned. The validator does not guess which title number is the headline.
  4. **Gate placement:** `decision_audit.gates_placement: appendix | closing` (default `appendix`); `closing` needs `owner_choice: true`, and then every gate has `placement: main`. This step checks the storyline only; gate slides use the existing layouts (an appendix table, or step cards under the primary action, `PAT-STR-003`), with no new renderer.
- **Boundary:** the card text is unchanged; it becomes `accepted` in the same change (`D-123`).

### D-130 — Audit Findings Reach the Slides: `audit_refs`, Open Questions and Gate Slides (2026-12-11)
- **Status:** Accepted
- **Context & Trade-off:** `D-129` checks the decision audit in the storyline only. Nothing links a finding to a slide, so a finding placed in the main deck or the appendix can be lost before G4. Read against their slides, all four decision benchmarks place their gates in the appendix and none has a gate slide; the showcase has no audit. Finding the link from numbers alone would misfire on small values (0, 6, 12) and cannot cover a finding with no number; a slide number in the storyline would be set before the appendix is settled and would need a new G2 stamp. The owner accepted all three recommendations.
- **Decision:**
  1. **Link:** `claim_evidence_contract.audit_refs[]` on a slide names the findings it shows (`strongest_alternative`, `flip_point`, `range`, `constraints[0]`, `gates[1]`). At G4 the validator warns when a finding placed `main` or `appendix` has no slide, sits only in the other part of the deck, shows none of its numbers on the slides that name it, or when a ref names no finding.
  2. **Open questions:** a finding with `open_question: true` needs no slide; it is asked before G2. Any other placed finding must be visible on a slide; speaker notes alone do not count.
  3. **Sample decks:** each of the four decision benchmarks and the showcase gains one appendix gate slide (`data_table`: metric, threshold, when, response); the showcase gains a `decision_audit`.
- **Boundary:** warnings only (`D-129` §1); the text of `PAT-STR-005` is unchanged; no new renderer.

### D-131 — Compile Entry Point: Finished Analysis First, Warnings, New Vietnamese Benchmark (2026-12-12)
- **Status:** Accepted
- **Context & Trade-off:** `v0.2` item 3 holds two jobs: carrying a finished analysis onto slides without changing its meaning (`PRIN-AI-005`), and redesigning an approved `.pptx` (item 3 of the 2026-12-01 feedback, which advises assessing demand before extending the architecture; `D-012` deferred it past the MVP). The first job fits the existing G1-G4 pipeline; the second needs a `.pptx` reader and in-place editing, because the renderer builds a new deck from the spec and would not keep the owner's charts and notes. The owner accepted all four recommendations.
- **Decision:**
  1. **Scope now:** build the meaning-preserving entry point (`entry: compile`). The `.pptx` redesign waits for real demand and stays in `BACKLOG.md`.
  2. **Input:** a finished analysis in a format the pipeline already reads (`MD`, `TXT`, `DOCX`, `PDF`). `PRIN-AI-005` becomes `accepted` with this step (`D-123`); the skills state that an approved `.pptx` is not supported yet.
  3. **Level:** every `PRIN-AI-005` check is a warning; a check may become an error once the benchmarks show no false positives. Comparing meaning unit by unit stays with `deck-reviewer` at G4.
  4. **Sample:** one new small Vietnamese benchmark on fictional data (about five or six slides) whose source holds a conditional answer, an alternative, a hedge and one self-contradiction. English is covered by regression tests.
- **Boundary:** the card text is unchanged; no new renderer.

### D-132 — Compile Hedges: Soft Claims and Approximations (2026-12-15)
- **Status:** Accepted
- **Context & Trade-off:** Run 4 (`50_evals/reports/2026-12-15_v0.2-item3-run4-compile-evaluation.md`) found that the `PRIN-AI-005` hedge check never fired on a real poster: `has_hedge` used only the `PRIN-VIS-006` list, which misses "appear", "around", "≈" and similar. Widening `HEDGE_RE` would change the title checks, so the new words stay apart. The owner approved the follow-up in chat ("Làm cả hai").
- **Decision:** `hedge_kinds()` reads two kinds of uncertainty: a soft claim (the `PRIN-VIS-006` words plus "appear", "seem", "likely", "suggest", "somewhat"; VI "có vẻ", "dường như", "có lẽ", "nhiều khả năng") and an approximation ("about", "around", "nearly" before a number, "approximately", "≈"; VI "xấp xỉ", "gần" before a number). "More likely to" and the same words in a plain meaning do not count. At G2 only a soft claim in the answer needs a hedged title; at G4 a soft claim needs soft-claim wording on the slide, and an approximation alone needs some uncertainty wording. Still warnings (`D-131`).
- **Fields:** the compile fields of `D-131` are named `entry`, `decision_units[]` (`id`, `kind`, `text`, `source_location`, `critical`) in the brief and `unit_map[]`, `corrections[]` in the storyline, as the contracts describe.
- **Boundary:** `HEDGE_RE` and the card texts are unchanged.

### D-133 — Run 5 Fixes: Rounded Sources, Non-Significance, the Source's Voice, Stamp Needs Approval (2026-12-16)
- **Status:** Accepted
- **Context & Trade-off:** Run 5 (`50_evals/reports/2026-12-16_v0.2-item3-run5-owner-compile-evaluation.md`) had three `PRIN-AI-005` false positives from two causes, titles that put the owner's conclusions in reported speech, and a G2 stamp written onto a draft. The owner approved the fixes in chat ("Commit và sửa tiếp").
- **Decision:**
  1. A unit number the source rounds (38) matches a slide value that rounds to it at the source's precision (38.3); a value outside it (38.7) does not.
  2. On the slide side of the G4 hedge check, "not (statistically) significant", "n.s." and "không có ý nghĩa thống kê" count as uncertainty wording.
  3. Skills: a compile states the source's conclusions in the deck's own voice; reported speech ("The study identifies …") only when the owner asks, for example for someone else's work. G1 asks whose work it is; the reviewer checks the voice.
  4. `stamp` (deckctl and validate_spec) refuses an artifact whose status field for the gate (`status`, `checkpoint_g2_status`, `checkpoint_g3_status`) is not `approved`.
- **Boundary:** `PRIN-AI-005` checks stay warnings; the stamp refusal is a command error, not a validator check.

### D-134 — Compile Decks Rebuild the Source's Own Figures First (2026-12-16)
- **Status:** Accepted
- **Context & Trade-off:** Run 5 (`50_evals/reports/2026-12-16_v0.2-item3-run5-owner-compile-evaluation.md` §5.7) turned the poster's figures into text boxes: six of nine slides were text, while run 4 had a chart for each finding. Nothing told `deck-visual-planner` that a finished analysis already chose its exhibits. The owner approved the recommended answers in chat ("Đồng ý").
- **Decision:**
  1. **Field at G1:** a decision unit may carry `source_figure`: the source's own label and form of the figure or table that shows it (e.g. "Figure 2: payment stress by income quintile, bars"). The context griller records it with the inventory; it is not machine-checked against the source.
  2. **Planner rule at G3:** for a unit with `source_figure`, the first option is the same form rebuilt as a native, editable chart or table from the numbers behind it. A different form is allowed when the source's form breaks a card (log-odds where marginal effects exist, a pie for a precise comparison) and is named in the G3 table with its reason. When the numbers behind the figure are not in `inputs/`, ask the owner for them; never place a picture of the chart (`ANTI-VIS-002`), and never read values off the image.
  3. **Opt-out on the slide:** `claim_evidence_contract.source_figure_dropped` gives the reason the owner saw at G3 for showing the unit without its figure.
  4. **Check (warning):** with `entry: compile`, a mapped unit with `source_figure` whose slides carry no chart, table, diagram or image and no `source_figure_dropped` raises a `G3 [PRIN-AI-005]` warning. One rule per unit; no share or count threshold (`CONF-024`).
- **Boundary:** the card texts are unchanged (`D-119`); a picture of the source's chart stays banned. The fallback "insert the original image when there is no data", offered in chat, was dropped because it conflicts with the accepted `ANTI-VIS-002`.

### D-135 — Sandboxed Agents: Font Check, Browser Profiles and the LibreOffice Retry (2026-12-16)
- **Status:** Accepted
- **Context & Trade-off:** Run 5 (`50_evals/reports/2026-12-16_v0.2-item3-run5-owner-compile-evaluation.md` §5.5-5.6) ran in Codex's sandbox: PowerPoint automation was refused, the headless browser failed in its crash reporter, LibreOffice needed a retry, four `pai_html_qa_*` folders were left behind, and `doctor` called Aptos missing although PowerPoint embedded it. The owner approved the follow-up in chat ("làm tiếp §5.5–5.6").
- **Decision:**
  1. `doctor` looks for Aptos in the Windows font lists first, then the font folders; a folder that exists but cannot be read makes the check "not checked" (with the folders named), not "not found".
  2. `html_qa` starts the browser without its crash reporter, keeps every profile of one QA run in one folder removed at the end, and sweeps its own folders older than ten minutes at the next run: a headless browser's late child can recreate a deleted profile.
  3. A failed LibreOffice conversion is retried once with the console binary on Windows, a temporary folder inside the render folder and software drawing (`SAL_DISABLESKIA`, `SAL_DISABLEGL`).
  4. `40_plugin/README.md` lists Codex on Windows with a sandboxed shell as partly tested, with these limits.
- **Boundary:** the retry and the browser flags are not yet verified inside Codex's sandbox; PowerPoint automation there stays unavailable, and no `--no-sandbox` browser flag is used.

### D-136 — Run 4 Follow-ups: Reveal Beats, Big-Number Tiles at G3, Negated Causes, Heatmap Key in HTML (2026-12-16)
- **Status:** Accepted
- **Context & Trade-off:** Run 4 (`50_evals/reports/2026-12-15_v0.2-item3-run4-compile-evaluation.md` §4.4) left four findings outside `PRIN-AI-005`. The owner asked for them in chat ("làm tiếp §4.4 của lần 4").
- **Decision:**
  1. **Reveal beats (PowerPoint):** in a reveal step, a series is left out only when neither it nor any of its points has a shown role; a kept series or point whose role is not yet shown is drawn in the context grey, so a point-level focal override waits for its beat, and a listed panel with no shown role is drawn grey instead of in its focal colour. `pptx_qa` warns when a reveal step looks the same as the step before it (`D-118`).
  2. **Big-number tiles at G3:** `deck-visual-planner` plans a tile that never repeats a number the title states, so the builder-stage `D-059` / `D-064` warning cannot overturn an approved G3 plan. The validator check is unchanged.
  3. **Negated causes:** a causal word directly negated ("associations, not causes", "does not drive", "rather than causes"; VI "không gây ra", "chứ không phải là nguyên nhân") is not causal wording for `PRIN-AI-003` / `D-040`; "not only … drives" still is.
  4. **Heatmap key in HTML:** the scale leaves half the last tick label's width beside it, so the label is not clipped (as the PowerPoint key already did).
- **Boundary:** the HTML reveal (experimental) still hides by role; card texts unchanged.

### D-137 — Value Labels on Negative Bars in PowerPoint (2026-12-17)
- **Status:** Accepted
- **Context & Trade-off:** Run 6 (`50_evals/reports/2026-12-17_v0.2-item3-run6-owner-compile-evaluation.md` §3.1) delivered negative labels on top of their bars. PowerPoint mirrors a data label's manual offset on a bar with a negative value; LibreOffice does not, so one file cannot be right in both. The owner asked for the fix and a check in chat ("Làm cả ba việc").
- **Decision:**
  1. The `.pptx` is written for PowerPoint: the whisker offset of a negative clustered bar has the sign of a positive one.
  2. LibreOffice QA images come from a temporary copy with those offsets turned round; hashes and manifests stay those of the delivered file.
  3. `qa` with PowerPoint on Windows measures value labels and bars of clustered bar charts. `TB6` (error, part of the overlap flag) is an end label on its own bar or whisker; series PowerPoint cannot read are a warning.
- **Boundary:** opened directly in LibreOffice Impress, those labels sit on the bar (stated in `40_plugin/README.md`). Stacked bars, lines and dot plots are not measured. Nothing is measured without PowerPoint.

### D-138 — The Build Keeps the Plan Approved at G3 (2026-12-17)
- **Status:** Accepted
- **Context & Trade-off:** In run 6 five of seven slides changed title, chart or amount of data after the owner approved G3, and nothing compared the spec with the plan. Reading the table the owner saw avoids a second copy of the plan that could differ from it.
- **Decision:**
  1. The "Selected Option & Layout" cell names chart family and layout in backticks by their schema names, and the number of values shown as `values: N`. What it does not name is not checked.
  2. **Check (warning):** once G3 is approved, a slide whose title, chart family or layout differs from its row, or which shows fewer values, is warned.
  3. A change goes to the owner first; `claim_evidence_contract.plan_change` then records it with their words and clears the warning.
- **Boundary:** warnings only. The validator cannot prove the owner said the recorded words. Card texts are unchanged (`D-119`).

### D-139 — Category Labels Are Checked Before the Build (2026-12-18)
- **Status:** Accepted
- **Context & Trade-off:** In run 6 the first build stopped with a `ValueError` in `fit_category_labels` after `validate` had passed. A separate estimate in the validator could disagree with the renderer, so `validate` draws the chart slides in memory instead (under a second on the benchmark decks). The owner chose this point of the run 6 report (§7).
- **Decision:**
  1. `validate` uses the renderer's own label fit, for the full slide and every reveal step. Labels that would stop the build are an error; labels the build would hide are a warning (periods such as years stay exempt). One finding per panel.
  2. The renderer's error names the slide and the panel.
  3. If the charts of a spec without schema errors cannot be drawn, `validate` warns that the labels were not checked.
- **Boundary:** charts with horizontal category labels under the axis in the PowerPoint renderer only. Table heights are still reported by the build, and labels are not split at hyphens.

### D-140 — "Crosses Zero" and "Null" Count as Uncertainty on the Slide (2026-12-18)
- **Status:** Accepted
- **Context & Trade-off:** In run 6 a slide that said its estimate "crosses zero" still got the `PRIN-AI-005` warning about a lost hedge (friction log F-08, report §2 and §7). The owner approved the follow-up in chat ("Commit rồi làm tiếp bước sau đó").
- **Decision:**
  1. On the slide side of the G4 hedge check, an interval or estimate that crosses, includes, contains, spans, overlaps or straddles zero, "is null" and "null result/finding/effect/estimate" count as uncertainty wording, beside the words of `D-133`. Vietnamese: "khoảng tin cậy (KTC) chứa / cắt / đi qua 0".
  2. The opposite does not count: "does not cross zero", "no interval includes zero", "excludes zero", "not null"; nor do a chart axis that includes zero, "null hypothesis" and "null and void".
- **Boundary:** still a warning, read per slide and not per claim. A bare noun ("the renter null", "3 minor nulls") does not count, because it can name results left off the slide. The source side, `HEDGE_RE` and the card texts are unchanged.

### D-141 — Significance from P-Values and Intervals, Not Only Stars (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** The `D-040` ledger check read only significance stars. On run 6 the source tables hold `p_value` and `ci95_low`/`ci95_high` columns, so all 28 entries came back "not machine-checked" (friction log F-03, report §7). An interval is weaker evidence than a p-value: the interval of any share excludes zero. The owner approved the follow-up in chat ("Duyệt và làm bước tiếp theo").
- **Decision:**
  1. In a table without stars, the ledger check reads the p-value in the cited row, at the 5% level of `D-046`. An entry that contradicts it is an error; "significant" at 0.05 <= p < 0.10 is a warning.
  2. Without a p-value it reads the interval. An interval that includes zero refutes "significant" (error). One that excludes zero proves nothing by itself: a warning asks for the test of the difference, or for `not_tested` when the entry is a level.
  3. `not_tested` entries are no longer reported as unchecked: they claim no test.
  4. The focal-estimate rule of `D-119` reads the same row for model estimates, so p >= 0.05 counts as not significant there too.
- **Boundary:** the header must be the first row and hold one p-value column or one pair of bounds; tables with several models side by side stay "not machine-checked". A bare `p` counts only beside an estimate or a test statistic, and a 99% interval is not used. Ratios are read by p-value only.

### D-142 — Cards Follow Their Panels, and Estimates Left Out Are Counted (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** The last two open points of the run 6 report (§7). (a) Slide 3 showed the renter sentence under the Mortgagor panel. The report read this as the agent's mistake; the spec was right (each annotation named its own panel), but the renderers laid the cards out in spec order, not panel order. So the fix is in the renderers, and no check that guesses from wording is added. (b) Slide 6 said "3 minor nulls" were left out; the source table has seven more contrasts, five of them significant. The owner approved the work in chat ("Duyệt, commit D-141 và làm bước tiếp theo").
- **Decision:**
  1. On slides with panels side by side or in a grid, annotations are drawn in the reading order of their panels, in PowerPoint, HTML and the previews. Numbered marks, and slides where a note names no panel, keep the spec's order.
  2. **Check (warning):** when a slide shows at least half the estimates of a source table with p-values, the ones no slide of the deck shows are counted, and any significant one is warned by name.
  3. `claim_evidence_contract.estimates_left_out` (`count`, `significant`, `reason`) records the omission and clears the warning; the validator recounts both numbers.
- **Boundary:** "at least half" is provisional: it separates run 6 slide 6 (11 of 18) from selections of 1 to 7 of 18 to 27 predictors in runs 2 and 3. Tables that mark significance by stars, or hold only intervals, are not counted. The number stated in the slide's own text stays with the reviewer.

### D-143 — The Build Adds Nothing of Its Own, and Warnings Are Right or Absent (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** Run 7 at G4 (`50_evals/reports/2026-12-19_v0.2-item3-run7-observations.md` §7). Nine of the ten warnings left on the corrected deck were false, while the faults that mattered raised none: a "PRIMARY ACTION REQUESTED TODAY" heading only in the HTML, a value axis stretched from -30..45 to -120..60 by long labels, an added card and a dropped strip. The owner ruled that such leftovers are fixed in the plugin, not by the test agent, and approved fixes 1 and 2 of §7 ("Sửa plugin ngay").
- **Decision:**
  1. **Statement slides** use one grid in PowerPoint, HTML and previews (`statement_columns`). No callout text: no main card, no heading, and the steps fill the width. A callout with exactly two steps and no side image fills the width with two equal columns; this changes `D-064` point 1 for that case only.
  2. **Axes:** the build lists every value axis drawn with another range than the spec's (`[AXIS]` lines). When end labels stretch an axis to more than 1.5 times its planned span, or do not fit a fixed axis, `validate` and the build warn.
  3. **`D-138`:** plotted values are counted (the check read a field that does not exist, so every chart had 0). The plan may state `cards: N`; a different number of text cards is warned, and a `plan_change` clears it only when it mentions the card, callout or strip.
  4. **`D-142`:** a slide that records `estimates_left_out` is recounted whatever share of the table it shows.
  5. **`D-043`:** a share written with decimals is accepted when it is in a CSV table the slide cites. **`D-040`:** "pp" names the unit of a percentage-point axis. **`PRIN-AI-005`:** "in their 30s–40s" is an age group, not a number; a number the source rounds ("around 50–70%") is kept by a more precise one on the slide. **`G4.6`:** titles on key and spotlight slides take that slide's own accent, so the spec's colour is not measured against the light background.
- **Boundary:** `cards: N` is checked only where the plan states it. A source number that is not rounded must still be shown as it is. The HTML axis can differ from the PowerPoint axis; both are listed. The 1.5 limit is provisional (run 7: 1.8; the corrected deck and all benchmarks: at most 1.5).

### D-144 — G3 Approves Only Exhibits That Were Drawn and Fit (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** In run 7 the owner approved a G3 table that could not be drawn on four slides (O-14), and its first version left out five significant estimates (O-10), the fault of run 6 again. Words alone cannot show room. A draft costs the agent one more file at G3, but the builder starts from that file, so the work is moved, not added. The owner approved fix 3 of §7 of the run 7 report ("làm tiếp việc 3").
- **Decision:**
  1. **The draft:** `deck-visual-planner` writes the selected chart or table of every planned slide to `artifacts/g3_draft.yaml`, with the fields of `slide_spec.yaml` and real data. It is a separate file, so `D-040` (no partial `slide_spec.yaml`) stands.
  2. **`deckctl.py draft`** checks it with the builder's own rules and draws it with the builder's own renderer into `renders/g3_draft/`. Errors: labels without room, value labels of several series over each other, a stretched axis, a headline over its limit, a table past its space, a number that does not match its source, significant estimates left out without a record (`D-142`), and any difference from the G3 table in chart, layout, `values: N` or `cards: N`. Other findings are warnings that the owner sees with the images.
  3. **`stamp --gate G3`** refuses a plan while an exhibit is undrawn, changed since its images, or has an error. A plan that names no chart or table needs no draft.
  4. **`validate`** now reports a table past its space and overlapping value labels before the build (open since `D-139`).
  5. **After G3,** the builder starts from the draft. A replacement is drawn there first, and the owner sees the old and the new image.
- **Boundary:** Only charts and tables are drafted, not diagrams, pictures or text slides. The gate reads chart names in backticks; a plan that names its charts only in prose is not stopped. Without PowerPoint or LibreOffice the checks still run and the owner opens `draft.pptx`. The stamp cannot prove that the owner looked at the images. A horizontal dot-and-whisker form is not built: horizontal bars with intervals do that job today.

### D-145 — One List of What the Source Says, One Comparison of the Final Words (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** In run 7 the owner was asked to confirm units without seeing that a recommendation was missing (O-2), approved a claim its own table contradicts (O-6), and words moved between G1 and G4 ("must", "voters", "Half of", a moved "gradually", a label that a correction had removed). The skills already asked for this in words. A list costs the owner some reading at G1; a missing statement costs a round at G4. The owner approved fix 4 of §7 of the run 7 report ("làm tiếp việc 4").
- **Decision (`entry: compile` only, except point 5):**
  1. **`deckctl.py trace`** writes `artifacts/source_trace.md`: every statement of the cited `.md` and `.txt` files and where it goes (G1), every critical claim that compares beside its table rows and their significance (G2), and every sentence of the slides and notes beside its nearest source statement, with the words the source lacks (G4).
  2. **G1:** a statement is in a unit or in the new `source_left_out[]` with a reason. `stamp --gate G1` refuses the brief while one is open.
  3. **G2:** the new `claim_checks[]` quotes each comparing claim, cites its rows and gives a verdict. `stamp --gate G2` refuses the storyline while one is unchecked, is called supported on rows that are not significant, or is weak or contradicted without a correction or the owner's words.
  4. **Warnings on words:** stronger than the source ("must", "outweigh", "phải"), other people than the source's ("voters"), a dropped "around", an adverb beside other words than in the source, words a correction removed, a `%` that stands only in `source_figure`.
  5. **All decks:** words of the making ("CSV", "logged correction", `inputs/…`) on slides or in notes are warned; a source line may name its table file. "Produces" and "creates" join the causal verbs for non-causal designs.
  6. **Skills:** the steps replace separate reminders; the seven skills together stay the size they were.
- **Boundary:** The word rules need source and slides in the same language; else the table is read by eye. A new fact in plain words ("household debt" on slide 1 of run 7) is listed in the table but not warned. Only `.md` and `.txt` sources are listed, and comparisons are tested only when `inputs/` holds `.csv` tables. The stamp proves that each statement has a place, not that the reason is good or that the owner read the list. O-8, O-9, O-20, O-22, O-23 and O-26 are skill rules without a check.

### D-146 — Recording the Review Does Not Make a Deck Stale (2026-12-19)
- **Status:** Accepted
- **Context & Trade-off:** A compiled deck carried a digest of the whole spec, and the review results and the owner's G4 decision are written into the spec after the build. `qa` therefore refused the accepted run 7 deck, although a rebuild gave identical slide, chart and notes XML (26 of 26 parts). The owner approved the fix.
- **Decision:**
  1. **`spec_digest.deck_digest`** goes into every compiled deck and render manifest. It leaves out only `g4_review_audit` and `rendered_png_qa`. The `finish` blocks count, because they change the slides, so `content_digest` is not reused.
  2. **`deck_matches_spec`** is the one comparison, in `deckctl.py qa` and the eval suite. It also accepts the digest of the whole spec, which decks built before this decision carry; the benchmarks need no rebuild.
  3. **`deck-reviewer`** rebuilds only when the slides changed after the last build.
- **Boundary:** A deck built before this decision whose review was recorded later, such as the run 7 deck, still counts as stale until it is rebuilt once. `qa` does not check the digest of the HTML deck.

### D-147 — Finalize the Plugin as `v0.2.0`; Run 8 Is Cancelled (2026-12-20)
- **Status:** Accepted
- **Context & Trade-off:** The owner asked to settle and finalize the plugin and skills, and will not continue the agent test runs on Antigravity. Finalizing now means that `D-144` (draft before G3) and `D-145` (source trace) ship tested by code and on copies of a real deck, but not by an agent in a real run.
- **Decision:**
  1. **Run 8 is cancelled.** Its kit stays outside the repository, unused.
  2. **The plugin version is `0.2.0`:** everything since `v0.1.0` (`D-120` to `D-146`).
  3. **The READMEs say plainly** which parts no agent has used in a real run.
  4. **No further work is planned.** Open backlog items are ideas, taken up only when a user or the owner asks.
- **Boundary:** This decision does not authorize a push, tag or release; each needs the owner's permission.

### D-148 — README for Non-Technical Users, in Seven Languages (2026-12-20)
- **Status:** Accepted
- **Context & Trade-off:** The README opened with commands. Many users only know that the skills exist and send their agent one message with the repository address, a report and a folder of tables; others want to know which skill fits which situation. An agent sent to the repository could also read `AGENTS.md` first, which is written for developing it. More languages mean more pages to keep in step.
- **Decision:**
  1. **`README.md` starts with one message to copy,** a line for a final report, what the user needs and what happens next. Commands move to "Install it yourself". A folded part tells agents how to carry out the message.
  2. **"Which skill when"** gives every skill its job, a situation and an example message, and names `deck-orchestrator` as the default.
  3. **`AGENTS.md` sends agents that only use the skills to the README** before any development rule.
  4. **Language links** stand at the top of every README: English (default and reference), Simplified Chinese, Japanese, Korean, Spanish, Brazilian Portuguese, Vietnamese. GitHub runs no scripts in a README, so each language is its own file. The translations are short versions with one structure and link to the English page for the rest. This extends the exception to the English-only rule (`D-006`, `D-116`).
- **Boundary:** The README languages are not deck languages: title and typography rules exist for English and Vietnamese only, and the other five pages say so. No native speaker has reviewed the translations. When the message, the skill table or the install commands change in English, change all seven files.

### D-149 — READMEs Written for Native Readers; Vietnamese Follows the Full English Outline (2026-12-20)
- **Status:** Accepted
- **Context & Trade-off:** The owner, a native Vietnamese speaker, found `README.vi.md` stiff and translated. All six translations came from one template filled with short strings, so they copied English sentence order. The owner compared two tones and chose the concise, neutral one of product documentation ("B").
- **Decision:**
  1. **Written from the meaning.** Each translated README gives the same facts as the English page in the sentence structure and word choice of its own language. Sentences need not match one to one.
  2. **`README.vi.md` follows the sections of `README.md`,** including the gallery, how it works, fit table and FAQ. It links to the English page only for the instructions to AI agents.
  3. **The other five stay short versions** with the structure of `D-148`.
- **Boundary:** amends `D-148` point 4 (one structure for all translations). Facts, commands, paths and what the copied messages ask for do not change. A change to any section of the English README now also needs a check of `README.vi.md`; the release note in it changes with each release. The five other pages were read by an agent, not by native speakers.

### D-150 — All README Translations Follow the Full English Outline (2026-12-20)
- **Status:** Accepted
- **Context & Trade-off:** `D-149` kept five translations short to save upkeep. The owner asked why those readers should get less than English and Vietnamese readers. Seven full pages cost more to keep in step.
- **Decision:** The Simplified Chinese, Japanese, Korean, Spanish and Brazilian Portuguese READMEs follow every section of `README.md`, written from the meaning as in `D-149`. Each also answers in its FAQ whether decks in its own language are supported. All translations link to the English page only for the instructions to AI agents.
- **Boundary:** Supersedes `D-149` point 3 and the "short versions" part of `D-148` point 4. A change to any section of the English README, and each release note, now needs a check of all six translations. No native speaker has reviewed the five pages.

### D-151 — Four Repairs After the First Real Run of `draft` and `trace` (2026-12-25)
- **Status:** Accepted
- **Context & Trade-off:** On 2026-12-25 an agent built a deck from an owner's long Vietnamese survey report, using `draft` (`D-144`) and `trace` (`D-145`) for the first time in a real run; the owner approved G1 to G4. Four faults came from the plugin: value labels were covered in the HTML deck while `html_qa` reported none; the owner approved greys and bold phrases at G3 that `validate` then refused; the chart changed size between two clicks; and `trace` reported 0 open points although 755 of 801 source statements had been closed by reasons given to whole chapters. A stacked bar with two background answers also had no allowed colours, because every kit has one context grey.
- **Decision:**
  1. **HTML labels:** grouped bars take the same share of a category as in PowerPoint, and their labels are drawn after all bars. `html_qa` reports a chart label that runs into a bar or prints over another label.
  2. **One set of rules for `draft` and `validate`:** `draft` runs the validator on its exhibits and reports its errors on charts, annotations, callouts and titles, and its colour warnings. G3 cannot be stamped with one open.
  3. **A second grey, in stacked bars only:** `context_grey_second` in `colour_kits.yaml` (`#C4C4C4` standalone, `#B1B1B1` live) meets the tier-2 floor and stays 0.12 ΔE from the first grey. A third grey is an error; two parts of one stack in one colour are a warning. One bold phrase per card stays the rule.
  4. **Clicks:** every step of a reveal keeps the room of the cards, the plot margins and the axis scale of the finished slide.
  5. **`trace` counts whole sections apart:** the list says how many statements were left out one by one and how many by a section-wide reason, with a table of those sections; `trace` and `stamp --gate G1` print the count. It informs the owner and does not block G1, because leaving out a chapter is a legitimate choice.
  6. **Vietnamese comparisons** now include trends across groups ("thấp dần"), multiples ("gấp đôi"), ranks, gaps, and two groups set side by side by their numbers. "Hơn hai phần ba" (over two thirds) is a size and no longer counts.
- **Boundary:** Extends `D-144`, `D-145` and the colour rule of `D-028`. `PRIN-DSN-007` gains one line on the second grey. On a shaded panel the live second grey falls just under its floor, so it stays on white. The comparison patterns still work by words: a comparison spread over two sentences without such words is not recognised. A finished-analysis deck in progress may show new open comparisons at G2. The other findings of the run are ideas in `BACKLOG.md`.

### D-152 — Version `0.2.1`: the Four Repairs, Without the Faster Trial Version (2026-12-25)
- **Status:** Accepted
- **Context & Trade-off:** An experiment on 2026-12-25 tried to make the skills faster and cheaper on a copy outside the repository. It measured six runs of the current plugin (`f007cb5`) and five of the third trial version on two tasks, with a scripted stand-in for the owner, and three blind judges per task. On average, the current plugin took 37.2 minutes and $9.25 on a poster and 23.9 minutes and $6.84 on a shorter Vietnamese report; the trial version took 20.6 minutes and $5.40, and 14.5 minutes and $4.54. The judges scored the trial version higher on the first task (17.8 against 15.0 of 20) and lower on the second (17.3 against 18.2). The owner found that it took too long and did not reach its goal, considered going back to `v0.2.0`, and chose to name the current state `v0.2.1`. `v0.2.0` would have lost the repairs of `D-151` without a known gain in speed.
- **Decision:**
  1. **The plugin version is `0.2.1`:** `v0.2.0` with the repairs of `D-151` and the READMEs of `D-148` to `D-150`. It has no other change.
  2. **Nothing of the trial version is adopted.** A fourth version was written but never measured. The idea stays in `BACKLOG.md`.
  3. **The release note** in all seven READMEs names the repairs first and keeps the news of `v0.2.0`.
- **Boundary:** The times and costs come from one computer and few runs, and the judges were agents. This decision does not authorize a push, tag or release; each needs the owner's permission.
