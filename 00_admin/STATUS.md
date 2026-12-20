# Project Status (`00_admin/STATUS.md`)

> **Last Updated:** 2026-12-20 (+07:00)
> **Active Phase:** **P7 — finalized at `v0.2.0`** (`D-147`); no further work is planned
> **Latest Handoff:** `2026-12-20_claude-code_v0.2.0-finalized.md` (internal handoff, not published)

## 1. Current State

- **Released:** `trongtrd/data-story-slide-deck` is **public** with release **`v0.1.0`** (2026-12-09, public `4e4739a`). **`v0.2.0` is finalized in this working copy; its publication waits for the owner's permission.**
- **Product:** seven skills, 93 accepted knowledge cards, plugin 0.2.0, editorial design system, five colour kits, English and Vietnamese.
- **New since `v0.1.0`** (`D-120` to `D-146`):
  - a finished analysis to slides without changing what it concludes (`entry: compile`, `D-131` to `D-134`);
  - every source statement and final word compared with the source (`deckctl.py trace`, `D-145`);
  - planned charts and tables drawn before G3 is approved (`deckctl.py draft`, `D-144`), and changes after G3 reported (`D-138`);
  - checks of titles, variety, significance, left-out estimates, label fit and bar labels (`D-123` to `D-143`);
  - numbered chart marks, estimates from drivers and a decision audit (`D-127` to `D-130`);
  - an accepted deck stays current after the owner's decision is recorded (`D-146`).
- **Agent runs:** six decks with a person at the gates; the last three scored 16/20 (runs 5 to 7). Run 8 is cancelled (`D-147`). **No agent has used `draft` and `trace` in a real run.**
- **Suite (2026-12-20, on the exported public tree):** lint 7 skills, 93/93 cards bound, negative 76/76, regression 408/408, runs 100/100 ×7, sync 0 drift, public audit 0 findings, clean install and smoke passed, Claude Code manifest valid.
- **Workflow (`D-098`):** work only in the Dropbox copy, commit, then `python 50_evals/scripts/publish_public.py -m "<message>" [--push]`. The public clone is `C:\GitHub Projects\data-story-slide-deck`; never edit it by hand. Every push publishes to a public repository.
- **Public tree:** excludes source notes, raw sources, dated handoffs, dated reports (`D-101`) and `90_archive/`.
- **No AI attribution anywhere** (`D-042`, `D-098`).

## 2. Remaining Work

1. **Publish `v0.2.0`**, once the owner permits: push, green CI on three systems, tag, release. Steps and release notes are in the latest handoff.
2. Nothing else is planned. Ideas stay in `BACKLOG.md` and are taken up only on request: the demo GIF (`D-116`), redesign of an existing `.pptx` (`D-131`), the correction of the run 6 and run 7 decks.

## 3. Owner Inputs

- Authorization for each public push, workflow run and release.
