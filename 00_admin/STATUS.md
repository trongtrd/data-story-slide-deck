# Project Status (`00_admin/STATUS.md`)

> **Last Updated:** 2026-12-25 (+07:00)
> **Active Phase:** **P7 — finalized at `v0.2.1`** (`D-152`), **not yet released**; the latest release is `v0.2.0` (2026-12-20, `D-147`)
> **Latest Handoff:** `2026-12-25_claude-code_v0.2.1-finalized.md` (internal handoff, not published)

## 1. Current State

- **Released:** `trongtrd/data-story-slide-deck` is **public** with release **`v0.2.0`** (2026-12-20, public `be58d1d`, annotated tag; private `c010e05`; CI run `50572941785` green on Ubuntu, Windows and macOS): https://github.com/trongtrd/data-story-slide-deck/releases/tag/v0.2.0. Before it: `v0.1.0` (2026-12-09, `4e4739a`). Contributors lists the owner only.
- **Product:** seven skills, 93 accepted knowledge cards, plugin 0.2.1, editorial design system, five colour kits, English and Vietnamese.
- **README (`D-148`):** starts with one message to copy, says which skill to use when, and has links to six translations. Public since 2026-12-20 (`c843639`, private `00b343d`; CI run `50576792957` green on Ubuntu, Windows and macOS). Rewritten for native readers, all six translations in full (`D-149`, `D-150`): public `682f934`, private `1ce695f`, CI run `50604946679` green on the same three systems. No native speaker has reviewed the Chinese, Japanese, Korean, Spanish and Portuguese pages. Every change to `README.md` needs a check of the six translations.
- **New since `v0.1.0`** (`D-120` to `D-146`):
  - a finished analysis to slides without changing what it concludes (`entry: compile`, `D-131` to `D-134`);
  - every source statement and final word compared with the source (`deckctl.py trace`, `D-145`);
  - planned charts and tables drawn before G3 is approved (`deckctl.py draft`, `D-144`), and changes after G3 reported (`D-138`);
  - checks of titles, variety, significance, left-out estimates, label fit and bar labels (`D-123` to `D-143`);
  - numbered chart marks, estimates from drivers and a decision audit (`D-127` to `D-130`);
  - an accepted deck stays current after the owner's decision is recorded (`D-146`).
- **Agent runs:** six decks with a person at the gates; the last three scored 16/20 (runs 5 to 7). Run 8 is cancelled (`D-147`). A seventh deck (14 slides, Vietnamese, from the owner's own report) was accepted at G4 on 2026-12-25, not scored; it was the first real run with `draft` and `trace`.
- **`v0.2.1` = `v0.2.0` plus the repairs of `D-151` and the rewritten READMEs.** The repairs are on public `main` (`b0af82f`, private `f007cb5`); the version number and the release notes are only in this working copy. HTML labels of grouped bars stay clear and are checked; `draft` applies the rules of `validate`; stacked bars may use a second grey; charts keep their size between clicks; `trace` counts statements closed by whole section apart and knows more Vietnamese comparisons. Six test decks were built with them by agents, with a scripted stand-in for the owner; all passed `validate` and QA.
- **Faster trial version (`D-152`):** tried on a copy outside the repository, stopped by the owner, nothing adopted.
- **Suite of `v0.2.1` (2026-12-25; regression, clean install and smoke on the exported public tree):** lint 7 skills, 93/93 cards bound, negative 76/76, regression 416/416, runs 100/100 ×7, sync 0 drift, public audit 0 findings, clean install and smoke passed, Claude Code manifest valid. CI has not run on `v0.2.1`; on the same code without the version number it was green on Ubuntu, Windows and macOS (run `51649659156`).
- **Workflow (`D-098`):** work only in the Dropbox copy, commit, then `python 50_evals/scripts/publish_public.py -m "<message>" [--push]`. The public clone is `C:\GitHub Projects\data-story-slide-deck`; never edit it by hand. Every push publishes to a public repository. If `git commit` fails with "unable to append to '.git/logs/HEAD'", repeat it as `git -c windows.appendAtomically=false commit …`.
- **Public tree:** excludes source notes, raw sources, dated handoffs, dated reports (`D-101`) and `90_archive/`.
- **No AI attribution anywhere** (`D-042`, `D-098`).

## 2. Remaining Work

**Next:** release `v0.2.1` once the owner permits: push, green CI on three systems, annotated tag, GitHub release. Steps and release notes are in the latest handoff. After that nothing is planned. Ideas stay in `BACKLOG.md` and are taken up only on request: the 16 other findings of the real run, the demo GIF (`D-116`), redesign of an existing `.pptx` (`D-131`), the correction of the run 6 and run 7 decks.

## 3. Owner Inputs

- Authorization for each public push, workflow run and release.
