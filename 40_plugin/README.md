# Data Story Slide Deck plugin

Seven agent skills that turn a report and its data into a story-driven deck with **native, editable PowerPoint charts**. The skills stop at four checkpoints for your approval: context, storyline, visual plan, and review. Every plotted number is checked against your input files.

| Skill | Checkpoint | Job |
|---|---|---|
| `deck-orchestrator` | — | Entry point; routes to the right stage and refuses to skip a checkpoint |
| `deck-context-griller` | G1 | Interviews you (≤ 4 questions per round, each with a recommended answer) and writes `context_brief.md` |
| `deck-storyline-builder` | G2 | Narrative arc and one takeaway title per slide (`storyline.md`) |
| `deck-visual-planner` | G3 | 2–3 chart options per slide, with what each one shows and hides |
| `deck-builder` | → G4 | Compiles `slide_spec.yaml` into `.pptx` + `.html` and renders QA images from the `.pptx` |
| `deck-reviewer` | G4 | Adversarial review against the checklist, the rendered slides, and your data |
| `deck-finisher` | G4 | Finish pass: looks at the renders and adjusts layout only (line breaks, chart and diagram heights) before your decision |

## Requirements

- Python 3.10+
- Microsoft PowerPoint **or** LibreOffice, to render QA images of the real `.pptx` (PowerPoint is used first; LibreOffice via `soffice` on PATH, a standard install location, or `DATA_STORY_SLIDE_DECK_SOFFICE`). Without either, decks still build: `renders/` then holds labelled previews and you check the `.pptx` yourself. `DATA_STORY_SLIDE_DECK_RENDERER=powerpoint|libreoffice|none` forces a choice.
- Optional: Microsoft Edge, Google Chrome or Chromium, to screenshot and check the `.html` deck (`renders/html/`). Without one, the HTML deck still builds and you check it yourself. `DATA_STORY_SLIDE_DECK_BROWSER` names a browser executable.

## Install

**Claude Code** (from the repository marketplace):
```bash
claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace
claude plugin install data-story-slide-deck@data-story-slide-deck
python ~/.claude/plugins/…/data-story-slide-deck/install.py --deps-only   # or run install.py from a clone
```
The `marketplace` branch holds only the marketplace file and points at this folder on `main`; Claude Code on Windows cannot add the full repository (`EPERM`, `D-117`). The skills appear as `data-story-slide-deck:deck-orchestrator` and so on. On first use, `deckctl.py` tells you if the Python environment is missing.

**Codex and Antigravity** (from a clone of the repository):
```bash
python 40_plugin/install.py                                   # user scope: ~/.agents/skills and ~/.gemini/config/skills
python 40_plugin/install.py --scope project --project-dir .   # project scope: ./.agents/skills
```
Add `--target claude-code` to also run the Claude Code commands above, `--target zcode` for ZCode (user scope `~/.zcode/skills`; open a new ZCode session afterwards), and `--target all` for every agent. Use `--uninstall` to remove only the skill folders the installer created.

The installer:
- creates a private environment in `~/.data-story-slide-deck/venv` (override with `DATA_STORY_SLIDE_DECK_HOME`);
- copies the plugin to `~/.data-story-slide-deck/plugin`;
- runs `deckctl.py doctor` and a smoke build of `examples/quickstart/`.

## Commands

Every skill step goes through one script. You can also run it yourself from any folder:

```bash
python <plugin-root>/scripts/deckctl.py doctor
python <plugin-root>/scripts/deckctl.py init --workspace ./my-deck          # inputs/ artifacts/ renders/ output/
python <plugin-root>/scripts/deckctl.py validate --workspace ./my-deck
python <plugin-root>/scripts/deckctl.py build --workspace ./my-deck [--live-reveal]
python <plugin-root>/scripts/deckctl.py qa --workspace ./my-deck [--target presentation_live_reveal.pptx]   # writes renders/qa_status.json
python <plugin-root>/scripts/deckctl.py draft --workspace ./my-deck   # checks and draws the planned charts before you approve G3
python <plugin-root>/scripts/deckctl.py trace --workspace ./my-deck   # slides of a finished analysis: compares them with your source, sentence by sentence
python <plugin-root>/scripts/deckctl.py stamp --artifact ./my-deck/artifacts/context_brief.md --gate G1 --approved-by "Your name"
python <plugin-root>/scripts/deckctl.py smoke
```

## What's inside

- `skills/`: the seven skills.
- `scripts/`: renderers, validator, and the `deckctl.py` CLI.
- `contracts/`: artifact schemas and the workflow specification.
- `knowledge/`: 93 knowledge cards the skills apply.
- `examples/quickstart/`: an original sample deck.

Contracts and knowledge are synced copies of the repository's `30_design/` and `20_knowledge/`. Edit those sources, not the copies.

## Scope: what the plugin does and leaves to you

> **What this plugin does.** It turns reports and data into clear, editable slides (`.pptx`, `.html`) using storytelling-with-data principles. It is built to work the same on any Windows or macOS computer: native PowerPoint charts, one calm design system in Aptos (Arial where Aptos is missing), and five tested colour kits. It does not design themes, pick decorative colours, or embed fonts. Fine-tuning after delivery is yours:
> - **Colour:** tie colour to the data and the message, or to your brand style guide. Keep grey for context and one accent for the point.
> - **Fonts:** if you switch fonts, make sure the font is installed on every computer that will open or present the deck, or export to PDF. For Vietnamese, check that it has every diacritic.

**Colour kits.** Every deck uses one of five tested kits: Orange (default), Blue, Plum, Amber, or Indigo, or your own brand colours run through the same checks. A kit is not a theme: it gives the focal data, a quieter second tier, a comparison entity, and the grey context one colour each. The kits were built lightness-first and checked so that every pair of colours that can share a chart stays distinguishable for people with red-green or blue-yellow colour blindness, in greyscale print, and on a projector. The values and a short "which kit when" guide are in [`contracts/colour_kits.yaml`](./contracts/colour_kits.yaml).

## Status and limitations

This is release `v0.2.1`. The platform checks below were made on `v0.1.0` or its release candidates unless a row says otherwise; the install routes have not changed since. What has and has not been tested:

| Area | Status | Detail |
|---|---|---|
| Evaluation suite and clean install | Verified | CI on Ubuntu, Windows and macOS (Python 3.12) |
| PowerPoint 16 on Windows 11 | Verified | Six decks opened, edited, saved, reopened and exported; 37 of 37 native charts intact |
| Agent runs | Partly | Six decks built end to end from a real survey report with a person at the gates: three on `v0.1.0` candidates (two on Antigravity, one on ZCode; 9, 11 and 15 out of 20) and three on `v0.2` development versions that start from a finished analysis (one on Codex, two on Antigravity; 16 out of 20 each). **The last additions have been used in one real run** (2026-12-25; accepted by the owner, not scored): drawing the plan before G3 (`deckctl.py draft`) and comparing source and slides (`deckctl.py trace`). It led to four repairs (`D-151`). Since then agents have built six decks with the repaired version, from two finished analyses, with a scripted stand-in for the owner at the gates; all six passed `validate` and QA. They are not counted as runs with a person. See [`50_evals/README.md`](../50_evals/README.md). |
| `claude plugin install` on a clean profile | Verified | Windows 11, Claude Code 2.1.280, fresh profiles (2026-12-02): `marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` then `install` works 3 of 3 times: plugin 0.1.0 enabled with all seven skills. Adding the full repository fails on Windows with `EPERM` once it holds more than about 160 files, hence the one-file branch. Ubuntu, macOS and Windows on GitHub Actions, Claude Code 2.1.334, fresh `CLAUDE_CONFIG_DIR` (2026-12-03, manual workflow `claude-install`): the same two commands enable the plugin with all seven skills on each. |
| Codex skill discovery | Verified | Windows 11, Codex CLI 0.162.1, fresh `CODEX_HOME` (2026-11-25): `codex plugin marketplace add trongtrd/data-story-slide-deck` and `codex plugin add data-story-slide-deck@data-story-slide-deck` install plugin 0.1.0, and all seven skills appear in the prompt Codex shows the model. |
| Codex on Windows, sandboxed shell | Partly | A full deck built with the owner at the gates (2026-12-16). The sandbox refuses PowerPoint automation (`E_ACCESSDENIED`), so QA images come from LibreOffice and text frames are not measured; check every slide in PowerPoint yourself. LibreOffice is retried once with a local temporary folder and software drawing when its first run fails. The headless browser may not start, and HTML QA is then recorded as `not_run`. `doctor` reports Aptos as "not checked" when it cannot read the font folders. |
| Antigravity on Windows, sandboxed shell | Partly | A full deck built with the owner at the gates (2026-12-16), all seven skills listed. The sandbox refuses PowerPoint automation and the headless browser does not start, so QA images come from LibreOffice, text frames and chart labels are not measured and HTML QA is `not_run`. Check every slide in PowerPoint yourself, or run `deckctl.py qa` in an ordinary terminal. |
| PowerPoint on macOS, including QA rendering through it | Verified | Checked by the owner on `v0.1.0-rc2` (2026-12-09): decks open and edit in PowerPoint on a Mac, and the automation exports QA images through it. |
| Projection on a real projector | Verified | Checked by the owner on `v0.1.0-rc2` (2026-12-09): a deck shown on a real projector. |
| Excel's chart-data window on Windows | Verified | Windows 11, Microsoft 365 (2026-12-03): 26 of 26 native charts in three decks (English, Vietnamese, live reveal) took an edit in Excel's chart-data window, redrew from it, and kept it as native charts after save and reopen. Edits made through PowerPoint's automation interface, which opens the same window. Not tried on macOS. |

Some numbers in the rules (for example the title length limit) are project heuristics, not SWD rules. The deck always needs your review at G4.

## Limits

- `build` requires approved G1–G3 artifacts and validates data before writing outputs. The bundled `smoke` command is a synthetic fixture and does not represent human approval. `smoke --keep` requires a new destination directory.
- Markdown source references resolve a unique exact heading; text references resolve a unique exact evidence line. Numeric sign must match. Binary sources need a reviewed CSV/text extraction for machine verification.
- A finished analysis goes in as text (`.md`, `.txt`, `.docx`, `.pdf`); redesigning an existing `.pptx` is not supported.
- HTML is a secondary/experimental output; use PPTX as the primary acceptance target.

- Language-specific title rules exist for English and Vietnamese only.
- HTML decks are screenshot in Edge, Chrome or Chromium when one is installed; otherwise they get Pillow previews, which are not authoritative QA images.
- QA images come from PowerPoint when it is installed; LibreOffice images can differ slightly from what PowerPoint shows.
- The `.pptx` is written for PowerPoint. Opened directly in LibreOffice Impress, value labels of negative bars with interval whiskers sit on the bar; the QA images made through LibreOffice correct for this.

## License

Code (`scripts/`, `install.py`) is Apache-2.0 ([`LICENSE`](./LICENSE)). Skills, contracts, knowledge cards, and examples are CC BY 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)). [`NOTICE`](./NOTICE) credits the *storytelling with data* work the knowledge cards are derived from, and lists third-party dependencies. This project is not affiliated with or endorsed by storytelling with data.
