<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="A slide from the Editorial showcase deck: a line chart of store staffing against plan beside a bar chart by role, under the title 'Barista hiring gaps leave stores 22 baristas short by December'" width="90%">
</p>

# Data Story Slide Deck

**English** | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**Turn a report and its data into a slide deck that tells a story, and that you can still edit.**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#license-and-attribution)

Data Story Slide Deck is a set of seven skills for AI agents, with installers for Claude Code, Codex, Antigravity and ZCode. The skills follow the *storytelling with data* (SWD) approach and stop at four checkpoints so you can approve the work. You get a PowerPoint file with **native charts whose data you can edit**, plus an HTML version. Every number on a chart is checked against your input files.

> [!NOTE]
> **Release `v0.2.1`** repairs four faults found while building slides from a real report: bars no longer cover value labels in the HTML deck, charts keep their size from click to click, colours and bold text are checked before you approve a chart instead of afterwards, and the agent tells you how many statements of your report were left out by whole section. New in `v0.2.0`: turn a finished report into slides without changing what it concludes, see every planned chart drawn before you approve it, and stricter checks of titles, uncertainty and wording. What has been tested is listed in [Status and limitations](./40_plugin/README.md#status-and-limitations).

[Start with one message](#start-with-one-message) · [Which skill to use](#which-skill-to-use) · [Install it yourself](#install-it-yourself) · [Why this exists](#why-this-exists) · [Gallery](#gallery) · [How it works](#how-it-works) · [Is this for you?](#is-this-for-you) · [FAQ](#faq)

---

## Start with one message

You do not need to know how the plugin works or type any command. Copy this message, fill in the brackets, and send it to your AI agent:

```text
Install the Data Story Slide Deck skills from https://github.com/trongtrd/data-story-slide-deck by following its README.
Then use the deck-orchestrator skill to make a presentation from my report [path to the report] and the result tables in [path to the folder].
The audience is [who]. The purpose is [what they should decide or understand].
Ask me about anything that is missing, and wait for my approval at every step.
```

**Is your report final?** If its conclusions must not change, add this line:

```text
The report's conclusions are final. Keep its conclusions and numbers, and ask me before you correct anything.
```

**What you need**

- An AI agent that can open files and run commands on your computer, such as Claude Code, Codex, Antigravity or ZCode. A chat website that cannot open the files on your computer will not work.
- Your report (Word, PDF or text) and the tables behind it (CSV or Excel). Charts are drawn from the tables, so the deck can only show numbers that are in your files.
- Python 3.10 or later. If it is missing, the agent will tell you.

**What happens next**

1. The agent installs the skills and reads your files. It may ask for your permission first.
2. It asks a few questions about your audience and purpose, each with a recommended answer.
3. It stops four times to show you its work: the context, the story, the charts, and the finished slides. Reply "Approved", or say in your own words what to change.
4. You get a PowerPoint file, `output/presentation.pptx`. To change a chart's data, right-click it and choose **Edit Data**.

<details>
<summary><b>For AI agents: how to carry out that message</b></summary>

1. The message above already approves the installation; if the user did not ask for it, ask first. Clone this repository outside the user's report folder, then install with the row for your platform under [Install it yourself](#install-it-yourself).
2. **Platform not listed?** Run `python 40_plugin/install.py --deps-only` from the clone. It only creates the Python environment, in `~/.data-story-slide-deck`; set `DATA_STORY_SLIDE_DECK_HOME` to use another folder.
3. If the new skills are not listed in the current session, do not stop: read `40_plugin/skills/deck-orchestrator/SKILL.md` in the clone completely and follow it. `${CLAUDE_PLUGIN_ROOT}` in the skills means the clone's `40_plugin` folder; replace it with that path in every command.
4. Create a new folder for the deck beside the user's files with `python 40_plugin/scripts/deckctl.py init --workspace <folder>`, and **copy** the report and tables into its `inputs/`. Never move or change the originals.
5. Talk to the user in their language and in plain words. Stop at G1, G2, G3 and G4, and continue only after the user approves in chat. If the report contradicts itself or its tables, ask which value to use, even when the user says it is final.
6. `AGENTS.md`, `00_admin/`, `20_knowledge/` and `30_design/` are for developing this repository. You do not need them to make a deck.

</details>

---

## Which skill to use

**Not sure? Use `deck-orchestrator`.** It checks how far your deck has got and runs the other skills in order. You only need to name another skill when you want to go back to a particular step. A step can start only after you have approved the ones before it.

| Skill | What it does | Use it when | Example message |
|---|---|---|---|
| `deck-orchestrator` | Runs the whole process | You start a deck or come back to an unfinished one | "Use deck-orchestrator to continue the deck in [folder]. Tell me which step we are at." |
| `deck-context-griller` | Step 1: audience, purpose, main message | The audience, the purpose or the main message changes | "Use deck-context-griller. The audience is now the board of directors; update the context." |
| `deck-storyline-builder` | Step 2: order of the slides and their titles | The story, the order or the titles need work | "Use deck-storyline-builder. Put the conclusion first and cut the deck to 8 slides." |
| `deck-visual-planner` | Step 3: the chart for each slide | A chart is hard to read or does not fit the message | "Use deck-visual-planner. Slide 4 is hard to read; show me other chart options." |
| `deck-builder` | Builds the PowerPoint file | You approved the charts, or a slide needs a repair | "Use deck-builder. I approved the chart plan; build the PowerPoint file." |
| `deck-reviewer` | Step 4: checks the slides against your data | You are about to present or send the deck | "Use deck-reviewer. Check the deck and list the questions my audience may ask." |
| `deck-finisher` | Adjusts the layout only | The content is right but the layout is not, before your final approval | "Use deck-finisher. Improve line breaks and chart heights; do not change words or numbers." |

---

## Install it yourself

You need Python 3.10 or later. Microsoft PowerPoint or LibreOffice is optional; it turns the `.pptx` into QA images. Full details and options are in [`40_plugin/README.md`](./40_plugin/README.md).

### Try it without an agent (about a minute)

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # private Python environment in ~/.data-story-slide-deck
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # builds the bundled two-slide example
```

You get `demo/output/presentation.pptx` (open it, right-click a chart and choose **Edit Data**: the numbers are there to change) and an HTML version. With PowerPoint or LibreOffice installed, `demo/renders/` also holds QA images of the real `.pptx`. The example is synthetic and skips the approval checkpoints; your own decks go through them.

### Use it with your agent

| Agent | Install |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace`, then `claude plugin install data-story-slide-deck@data-story-slide-deck`. The `#marketplace` branch holds only the marketplace file, which Claude Code on Windows needs (the full repository fails there with `EPERM`). |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck`, then `codex plugin add data-story-slide-deck@data-story-slide-deck`; or `python 40_plugin/install.py` from a clone. |
| **Antigravity** | `python 40_plugin/install.py` from a clone. |
| **ZCode** | `python 40_plugin/install.py --target zcode` from a clone. |

The installer creates a private environment in `~/.data-story-slide-deck`, copies the skills where each agent looks for them, and runs a smoke build; `--uninstall` removes only what it created. With the plugin routes, the skills tell you on first use if the Python environment is missing and how to create it.

Then send the message under [Start with one message](#start-with-one-message), without its first line.

---

## Why this exists

Ask an agent for a deck and you usually get bullet points on a template, charts that are pictures you cannot edit, or numbers that no longer match the source. These skills work differently.

| | |
|---|---|
| **Charts you can still edit** | Native PowerPoint charts with their data inside: restyle them, change a value and the bars move. In PowerPoint 16 on Windows, 37 of 37 charts survived open, edit, save and reopen. |
| **Numbers that trace to your files** | Every plotted value points to a cell or a line in your inputs, and the validator compares them before anything is built. |
| **You approve before slides exist** | Four checkpoints: context, storyline, visual plan, then build and review. A later stage refuses to run on an unapproved or changed earlier file. |
| **A story, not a data dump** | The *storytelling with data* approach: one takeaway title per slide, titles that read as the story on their own, grey context with one focal colour. |
| **Checks that are code, not opinion** | `validate` and `qa` print their verdict. With PowerPoint on Windows, every text frame is measured for clipped and overlapping text. |
| **What the checks do not catch** | Whether the story is right for your audience, labels inside charts, images, and anything on PowerPoint for Mac. You review the deck at G4. |

You get `output/presentation.pptx`, an HTML version, the approval records (`context_brief.md`, `storyline.md`, `slide_spec.yaml`, `review_report_g4.md`) and QA images rendered from the real `.pptx`.

---

## Gallery

These slides come from the benchmark decks in [`50_evals/runs/`](./50_evals/runs/). Their scenarios, companies and numbers are invented. The Editorial showcase is rendered in PowerPoint; the other benchmarks are rendered in LibreOffice so that CI compares like with like on every operating system.

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="Paired bar charts of payoff and effort with a recommendation line"><br><b>Payoff and effort side by side</b>, with the decision</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="Heatmap table of the store scorecard"><br><b>Heatmap table</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="Strip plot of waiting times by daypart"><br><b>Strip plot</b>: every store as a dot</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="Small multiples of competency scores by unit"><br><b>Small multiples</b> on a shared scale</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="Stacked bars of revenue by product in the blue colour kit"><br><b>Stacked bars</b> in the Blue colour kit</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="Vietnamese diverging stacked bars by cooperative size"><br><b>Vietnamese deck</b>: diverging stacks with side totals</td>
  </tr>
</table>

---

## How it works

```mermaid
flowchart LR
    IN["Your report<br/>and data"] --> G1["G1<br/>Context"]
    G1 --> G2["G2<br/>Storyline"]
    G2 --> G3["G3<br/>Visual plan"]
    G3 --> G4["G4<br/>Build and review"]
    G4 --> OUT["Deck<br/>.pptx + .html"]
```

| Gate | What you approve | File |
|---|---|---|
| **G1 Context** | Who decides, what they must do, the one-sentence Big Idea | `context_brief.md` |
| **G2 Storyline** | The narrative arc and one takeaway title per slide | `storyline.md` |
| **G3 Visual plan** | 2–3 chart options per slide, with what each shows and hides | visual plan in `storyline.md`, plus a draft `slide_spec.yaml` |
| **G4 Build and review** | The deck compiled from `slide_spec.yaml`, rendered, reviewed and given a finish pass, then your decision | `output/`, `renders/` and `review_report_g4.md` |

Four principles run through every stage:

1. **You decide; the agent drafts.** The agent never invents audience context. It asks you, at most four questions per round, each with a recommended answer.
2. **Process before pixels.** A later stage refuses to run on an unapproved or changed earlier file.
3. **Editable output.** Charts are native PowerPoint charts, not pictures.
4. **Works on any computer.** System fonts (Aptos, with Arial as the fallback) and five colour kits tested for colour blindness, greyscale print and projectors. Brand themes and custom fonts are left to you.

What each of the seven skills does is under [Which skill to use](#which-skill-to-use).

---

## Is this for you?

| Your situation | Use it? | Why |
|---|---|---|
| You have a report and its data and need a deck for a decision or a pre-read | Yes | This is the core use. |
| You want charts you can still edit in PowerPoint | Yes | Charts are native, with their data inside. |
| You want a person to approve the context, story and chart choices before slides exist | Yes | Four checkpoints; later stages refuse to skip them. |
| Your deck is in English or Vietnamese | Yes | Title and typography rules exist for these two languages. |
| Your deck is in Chinese, Japanese, Korean, Spanish or Portuguese | With care | You can ask for it, but the language rules and title checks do not cover it and it has not been tested. Check titles, line breaks and fonts yourself. |
| You want a branded theme, custom fonts or decorative colour | Not included | The plugin ships one calm design system and five colour kits; any brand styling is up to you once you have the file. |
| You have numbers but no source files to trace them to | No | Every plotted value must point to a cell or a line in your inputs. |
| You want a finished deck with no review | No | The agent drafts; you review at G4. |
| You need HTML as the primary output | Not yet | HTML is secondary and its typography is checked less strictly. |

---

## Evaluation

Seven benchmark decks, in English and Vietnamese, are scored on a 100-point rubric. Only machine-verified checks score, and a full score means the deck is mechanically sound; whether it tells the right story is still your call. The benchmarks, the rubric, the agent runs so far and the commands to run the checks are in [`50_evals/README.md`](./50_evals/README.md).

---

## FAQ

<details>
<summary><b>Does the deck open in Keynote or Google Slides?</b></summary>

The charts are standard PowerPoint charts. Tests so far use PowerPoint 16 on Windows and LibreOffice; Keynote and Google Slides are not tested.
</details>

<details>
<summary><b>Do I need an API key or an internet connection?</b></summary>

No extra API key: the skills run inside the agent you already use, and the Python scripts run on your computer. You need the internet only to install them, and for your agent itself if it works online.
</details>

<details>
<summary><b>Can I use my brand colours and fonts?</b></summary>

Brand colours, yes: say so at G1 and the agent maps one of them to the focal colour and checks its contrast. A brand font works if it is installed on every computer that opens the deck. A brand `.potx` template is not supported.
</details>

<details>
<summary><b>Why does the agent ask me so many questions?</b></summary>

It never invents who the audience is or what they must decide. It asks at most four questions per round, each with a recommended answer, so you can accept the recommendations and move on.
</details>

<details>
<summary><b>Can I skip a checkpoint?</b></summary>

No. A later stage refuses to run until the earlier file is approved, and the deck is finished only when you accept it at G4.
</details>

---

## Repository structure

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # for people / for AI agents
├── 00_admin/               # status, roadmap, backlog, decisions, conventions
├── 10_sources/SOURCES.md   # sources studied (notes stay private)
├── 20_knowledge/           # 93 knowledge cards the skills apply
├── 30_design/              # workflow and artifact schemas
├── 40_plugin/              # the product: skills, scripts, installer
└── 50_evals/               # benchmarks, rubric, and test scripts
```

Edit `20_knowledge/` and `30_design/`, not their copies in `40_plugin/`; `50_evals/scripts/sync_plugin_resources.py` updates the copies. **AI coding agents working on this repository start at [`AGENTS.md`](./AGENTS.md).**

---

## License and attribution

Code is Apache-2.0 ([`LICENSE`](./LICENSE)). Knowledge cards, skills, contracts, documentation and examples are CC BY 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)).

The approach builds on the books, posts and *SWD + AI Primer* by **Cole Nussbaumer Knaflic** and the **storytelling with data** team ([storytellingwithdata.com](https://www.storytellingwithdata.com/)), with secondary sources credited in [`NOTICE`](./NOTICE). The cards and skills are written in this project's own words; no source text, images or PDFs are distributed. This project is not affiliated with or endorsed by storytelling with data.
