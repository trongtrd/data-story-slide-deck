# Project Status (`00_admin/STATUS.md`)

> **Last Updated:** 2026-12-03 05:00 (+07:00)
> **Active Phase:** **P7 — Public Plugin Packaging & Release** (milestone A closed `D-039`; milestone B in progress)
> **Latest Handoff:** `2026-12-03_0500_claude-code_feedback-patch.md` (internal handoff, not published)

## 1. Current State

- **Released:** `trongtrd/data-story-slide-deck` is **public** with pre-release `v0.1.0-rc2` (`D-118`; rc1 `D-101`). Its history has no AI co-author; Contributors lists the owner only. Public `main` and a one-file `marketplace` branch (`D-117`); public `cc2180a`, branch `f479155`; CI green on Ubuntu, Windows and macOS.
- **Name:** Data Story Slide Deck (`data-story-slide-deck`, `D-099`); the Dropbox folder keeps its old name.
- **Workflow (`D-098`):** work only in the Dropbox copy, commit, then `python 50_evals/scripts/publish_public.py -m "<message>" [--push]`. The public clone is `C:\GitHub Projects\data-story-slide-deck`; never edit it by hand. Every push publishes to a public repository.
- **Public tree:** excludes source notes, raw sources, dated handoffs, dated reports (`D-101`) and `90_archive/`.
- **Product:** 87 accepted knowledge cards, seven skills, plugin 0.1.0, editorial design system (`D-065`-`D-097`), image and quote layouts (`D-104`-`D-108`).
- **Cards of 2026-11-25:** `PRIN-AI-004` bound to G1 (`D-109`); `PAT-VIS-014`, `PAT-DSN-007`, `PAT-VIS-015`, `PAT-DSN-008` bound to the planner, reviewer and builder (`D-110`, `D-111`).
- **Text geometry (`D-112`-`D-114`):** with PowerPoint on Windows, `qa` measures every text frame (TB1-TB5) and the validator cross-checks the overlap flag; the showcase is measured (190 frames, 0 errors).
- **README (`D-102`, `D-116`):** hero slide, try-it-without-an-agent block, "Why this exists", install table per agent, English and Vietnamese prompts, gallery, gate diagram, FAQ; a short `README.vi.md`; social preview uploaded by the owner. The tested/untested table is in `40_plugin/README.md` ("Status and limitations").
- **Platform (`D-115`, `D-117`):** Codex discovery verified. Claude Code on Windows cannot add the full repository (`EPERM` above about 160 files); the `marketplace` branch (`<repo>.git#marketplace`) installs from GitHub 3 of 3 times, and the READMEs give that command.
- **Feedback patch (`D-118`, `D-119`):** outside review triaged; F0-F4 done (QA covers every deck with `renders/qa_status.json`; research climax; primary estimate may be focal); `v0.1.0-rc2` published 2026-12-03. F5 checks next.
- **Suite:** lint 7 skills, 87/87 cards bound, negative 76/76, regression 249/249 with the default browser (`html_qa.py` skips a browser that returns an empty DOM), runs 100/100 ×6, sync 0 drift, audit 0 findings.
- QA renders: PowerPoint first, else LibreOffice, else labelled previews (`D-044`). No AI attribution anywhere (`D-042`, `D-098`).

## 2. Remaining Work

0. **Next (F5, `BACKLOG.md`):** Excel's chart-data window on Windows passed (26/26 charts, 2026-12-03); the Claude Code install passed on Ubuntu, macOS and Windows runners (workflow `claude-install`, 2026-12-03); CI actions moved to `v7` (Node 24). Agent-side F5 is done.
0b. The owner's checks on rc2: PowerPoint on macOS, a real projector. After each, update the pre-release note (`README.md`, `README.vi.md`) and the `40_plugin/README.md` table together.
1. Optional: the owner sends the `EPERM` draft report (`50_evals/reports/2026-12-02_claude-code-eperm-issue-draft.md`).
2. Then tag `v0.1.0` and a full release (owner authorization); then the demo GIF from a real agent session (`D-116`).
3. Optional: `expected_signal` field and clustered-series warning (`D-111`); geometry phase 2; ablation run; ask GitHub Support to purge the three replaced commits.
4. Deferred: three-column and Vietnamese evidence-column benchmarks (need a dataset with three honest criteria).

## 3. Owner Inputs

- Authorization for each public push and for the final release.
- The hardware checks above.
