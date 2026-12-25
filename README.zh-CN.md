<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="示例幻灯片：折线图对比门店实际人数与计划，旁边的条形图按岗位拆分" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | **简体中文** | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**用报告和数据做出有故事线的 PPT，做完还能继续改。**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#许可证与致谢)

Data Story Slide Deck 是一套给 AI 智能体用的技能，共七个，支持 Claude Code、Codex、Antigravity 和 ZCode，参考了 *storytelling with data*（SWD）的方法。制作过程中有四次确认，内容始终由你把关。最后你会拿到一个 PowerPoint 文件，外加一个可以在浏览器里看的 HTML 版本。PowerPoint 里的**图表不是图片，数据可以直接修改**，图上的每个数字也都和你的原始文件核对过。

> [!NOTE]
> **`v0.2.1` 版**修复了用真实报告制作幻灯片时发现的四个问题：HTML 版里柱子不再遮住数值标签；逐步点击时图表大小保持不变；颜色和加粗在你确认图表之前就检查，而不是之后；因为整节略去而没有放进幻灯片的内容有多少条，智能体会告诉你。`v0.2.0` 版新增：可以把已经定稿的报告做成幻灯片，结论保持不变；确认图表方案之前，能先看到每张图画出来的样子；对标题、措辞和不确定性表述的检查也更严格。哪些内容测试过，见 [Status and limitations](./40_plugin/README.md#status-and-limitations)（英文）。

[开始使用](#发一条消息就能开始) · [选技能](#该用哪个技能) · [自己安装](#自己动手安装) · [为什么做这个项目](#为什么做这个项目) · [示例](#示例幻灯片) · [工作流程](#工作流程) · [适合你吗](#适合你吗) · [常见问题](#常见问题)

---

## 发一条消息就能开始

不需要懂技术，也不用敲命令。复制下面这段话，把方括号里的内容换成你自己的，发给 AI 智能体就行：

```text
请按照 README 的说明，从 https://github.com/trongtrd/data-story-slide-deck 安装 Data Story Slide Deck 技能。
然后使用 deck-orchestrator 技能，根据我的报告 [报告的路径] 和 [文件夹的路径] 里的结果表格制作演示文稿。
听众是 [谁]。目的是 [希望他们决定或了解什么]。
缺少信息时请问我，每一步都等我确认后再继续。
```

**报告已经定稿，结论不能动？** 再加上这一句：

```text
报告的结论已经确定。请保留结论和数字，如需更正，请先问我。
```

### 需要准备什么

- 一个能在你电脑上打开文件、运行命令的 AI 智能体。只能在网页里聊天、读不到本地文件的工具用不了。
- 你的报告（Word、PDF 或纯文本），以及报告用到的数据表（CSV 或 Excel）。图表就是根据这些表格画的，所以幻灯片里只会有你文件中已有的数字。
- Python 3.10 或更高版本。没装也没关系，智能体会提醒你。

### 发出之后

1. 智能体会安装技能、读取你的文件，动手前可能会先征求你的同意。
2. 接着它会问几个问题，弄清楚讲给谁听、想达到什么目的。每个问题都带有建议答案。
3. 听众与目的、故事线、图表、成品幻灯片，这四样会依次拿给你看。没问题就回复“同意”，有想改的地方直接说。
4. 完成后你会得到 PowerPoint 文件 `output/presentation.pptx`，右键点击图表，选择“编辑数据”就能修改。

给 AI 智能体看的详细步骤在[英文版 README](./README.md#start-with-one-message) 的 “For AI agents” 部分。

---

## 该用哪个技能

**拿不准就用 `deck-orchestrator`。** 它会看看幻灯片做到了哪一步，再按顺序调用其他技能。只有想回头改某一步时，才需要点名用别的技能。前面的步骤确认之后，才能进行下一步。

| 技能 | 负责什么 | 什么时候用 | 可以这样说 |
|---|---|---|---|
| `deck-orchestrator` | 统筹整个流程 | 新做一份，或者接着做没完成的 | 用 deck-orchestrator 接着做 [文件夹] 里的幻灯片，告诉我现在到哪一步了。 |
| `deck-context-griller` | 第 1 步：明确听众、目的和核心信息 | 这三项中有任何一项变了 | 用 deck-context-griller。听众改成董事会了，请重新梳理听众和目的。 |
| `deck-storyline-builder` | 第 2 步：安排幻灯片的顺序和标题 | 故事线、顺序或标题需要调整 | 用 deck-storyline-builder。把结论放到最前面，压缩到 8 页。 |
| `deck-visual-planner` | 第 3 步：为每页选图表 | 图表看不明白，或者没把意思讲清楚 | 用 deck-visual-planner。第 4 页不好懂，给我看看其他图表方案。 |
| `deck-builder` | 生成 PowerPoint 文件 | 图表方案已经确认，或者某一页要修 | 用 deck-builder。图表方案我确认了，请生成 PowerPoint 文件。 |
| `deck-reviewer` | 第 4 步：拿你的数据核对幻灯片 | 上台讲或发给别人之前 | 用 deck-reviewer。检查这份幻灯片，再列出听众可能会问的问题。 |
| `deck-finisher` | 只调版式，不动内容 | 内容没问题、版式还差一点，而且你还没做最终确认 | 用 deck-finisher。调整一下换行和图表高度，文字和数字都不要动。 |

---

## 自己动手安装

需要 Python 3.10 或更高版本。Microsoft PowerPoint 或 LibreOffice 可装可不装，装了就能把幻灯片导出成图片来检查。完整说明和其他选项见 [`40_plugin/README.md`](./40_plugin/README.md)（英文）。

### 不用智能体，先试一下（约一分钟）

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # 在 ~/.data-story-slide-deck 里创建独立的 Python 环境
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # 生成自带的两页示例
```

运行后会得到 `demo/output/presentation.pptx` 和一个 HTML 版本。打开 PowerPoint 文件，右键点击图表，选择“编辑数据”，就能看到并修改里面的数字。如果装了 PowerPoint 或 LibreOffice，`demo/renders/` 里还会有从这个 `.pptx` 导出的检查图片。示例用的是虚构数据，也跳过了确认环节；你自己的幻灯片则会逐一经过四次确认。

### 装到你的智能体里

| 智能体 | 安装方法 |
|---|---|
| **Claude Code** | 先运行 `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace`，再运行 `claude plugin install data-story-slide-deck@data-story-slide-deck`。地址末尾的 `#marketplace` 不能省，否则 Windows 上的 Claude Code 会去下载整个仓库，并报 `EPERM` 错误。 |
| **Codex** | 先运行 `codex plugin marketplace add trongtrd/data-story-slide-deck`，再运行 `codex plugin add data-story-slide-deck@data-story-slide-deck`。也可以克隆仓库后运行 `python 40_plugin/install.py`。 |
| **Antigravity** | 克隆仓库后运行 `python 40_plugin/install.py`。 |
| **ZCode** | 克隆仓库后运行 `python 40_plugin/install.py --target zcode`。 |

安装程序会在 `~/.data-story-slide-deck` 里创建独立的 Python 环境，把技能复制到各个智能体读取的目录，再试做一份示例。用 `--uninstall` 卸载时，只删除安装程序自己创建的内容。如果是以插件方式安装，第一次使用时发现缺少 Python 环境，技能会提醒你，并告诉你怎么创建。

装好之后，把[前面那条消息](#发一条消息就能开始)去掉第一句再发出去。

---

## 为什么做这个项目

让 AI 做 PPT，拿到的往往是套了模板的几条要点、改不了的图表截图，或者和原报告对不上的数字。这套技能换了一种做法。

| | |
|---|---|
| **图表随时能改** | 用的是 PowerPoint 自带的图表，数据就在里面：改一个数，柱子跟着变，样式也可以换。在 Windows 版 PowerPoint 16 上测试，37 张图表经过打开、修改、保存、再打开，全部完好。 |
| **数字都有出处** | 图上的每个数值都对应你文件里的某个单元格或某一行，生成幻灯片之前会由程序逐一比对。 |
| **先确认，再制作** | 一共确认四次：听众与目的、故事线、图表方案，最后是做好并检查过的幻灯片。前一步没有确认，或者确认后又被改动，后一步就不会运行。 |
| **讲故事，而不是堆数据** | 按照 *storytelling with data* 的方法，每页用一个标题直接说出结论，只读标题也能看懂整个故事。次要数据用灰色，只有重点才用强调色。 |
| **检查靠程序，不靠感觉** | `validate` 和 `qa` 两个命令会给出明确的检查结果。在装有 PowerPoint 的 Windows 上，还会逐个测量文本框，找出被截断或重叠的文字。 |
| **程序查不出来的** | 故事是否适合你的听众、图表内部的标签、图片，以及在 Mac 版 PowerPoint 上的显示效果。这些需要你在最后一次确认（G4）时自己看。 |

除了 `output/presentation.pptx` 和 HTML 版本，你还会拿到各步骤的确认记录（`context_brief.md`、`storyline.md`、`slide_spec.yaml`、`review_report_g4.md`），以及从这个 `.pptx` 导出的检查图片。

---

## 示例幻灯片

下面这些幻灯片来自 [`50_evals/runs/`](./50_evals/runs/) 里的评测用例，其中的场景、公司和数字都是虚构的。Editorial 这一份用 PowerPoint 导出图片；其余的用 LibreOffice 导出，这样自动检查在不同操作系统上的结果才有可比性。

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="两张并排的条形图，对比收益和投入，并附一行建议"><br><b>收益与投入并排对比</b>，并附上决策建议</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="用热力图表格展示各门店的评分"><br><b>热力图表格</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="按时段展示等候时间的分类散点图"><br><b>分类散点图</b>：每个点代表一家门店</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="用一组小图展示各科室的能力评分"><br><b>多张小图</b>，共用同一刻度</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="蓝色配色的堆积柱形图，按产品展示收入"><br><b>堆积柱形图</b>，使用蓝色配色</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="越南语幻灯片：按合作社规模展示的双向堆积条形图"><br><b>越南语幻灯片</b>：双向堆积条形图，两侧标有合计</td>
  </tr>
</table>

---

## 工作流程

```mermaid
flowchart LR
    IN["你的报告<br/>和数据"] --> G1["G1<br/>听众与目的"]
    G1 --> G2["G2<br/>故事线"]
    G2 --> G3["G3<br/>图表方案"]
    G3 --> G4["G4<br/>制作与检查"]
    G4 --> OUT["幻灯片<br/>.pptx + .html"]
```

| 确认环节 | 你要确认什么 | 文件 |
|---|---|---|
| **G1 听众与目的** | 由谁做决定、需要他们做什么，以及用一句话概括的核心信息（Big Idea） | `context_brief.md` |
| **G2 故事线** | 故事怎么展开，以及每页那个点明结论的标题 | `storyline.md` |
| **G3 图表方案** | 每页 2–3 个备选图表，并说明各自突出了什么、又会掩盖什么 | `storyline.md` 里的图表方案，外加 `slide_spec.yaml` 草稿 |
| **G4 制作与检查** | 根据 `slide_spec.yaml` 生成的幻灯片，已导出图片、检查并调整过版式，最后由你决定 | `output/`、`renders/` 和 `review_report_g4.md` |

整个流程遵循四条原则：

1. **智能体起草，你来决定。** 智能体不会自己猜听众是谁，而是直接问你。每轮最多四个问题，每个都带有建议答案。
2. **先定内容，再做页面。** 前一步没有确认，或者确认后又改过，后一步就不会运行。
3. **成品可以编辑。** 文件里放的是 PowerPoint 图表，不是贴上去的图片。
4. **换台电脑也能用。** 使用系统字体（Aptos，没有时用 Arial），并提供五套配色，都针对色觉障碍、黑白打印和投影测试过。品牌主题和自定义字体需要自行设置。

七个技能各自负责什么，见[该用哪个技能](#该用哪个技能)。

---

## 适合你吗

| 你的情况 | 适合吗 | 原因 |
|---|---|---|
| 有报告和数据，要做一份用来汇报决策或会前阅读的幻灯片 | 适合 | 这正是它的主要用途。 |
| 希望图表能在 PowerPoint 里继续修改 | 适合 | 用的是 PowerPoint 图表，数据就在里面。 |
| 希望在动手做页面之前，先确认听众与目的、故事线和图表 | 适合 | 有四次确认，而且不能跳过。 |
| 做英语或越南语幻灯片 | 适合 | 这两种语言有专门的标题和排版规则。 |
| 做中文、日语、韩语、西班牙语或葡萄牙语幻灯片 | 需要留意 | 可以做，但语言规则和标题检查还不覆盖这些语言，也没有测试过。标题、换行和字体请自己检查。 |
| 需要品牌主题、自定义字体或装饰性配色 | 不提供 | 只提供一套简洁的设计和五套配色，品牌样式需要你拿到文件后自己加。 |
| 有数字，但没有可以核对的原始文件 | 不适合 | 图上的每个数值都必须对应你文件里的某个单元格或某一行。 |
| 想直接拿到成品，不想检查 | 不适合 | 智能体只负责起草，G4 需要你来审。 |
| 主要想要 HTML 版本 | 暂时不适合 | HTML 只是附带的版本，排版检查也没有那么严格。 |

---

## 评测

我们用七份英语和越南语幻灯片做评测，满分 100 分，只有程序能验证的项目才计分。满分只说明技术上没有问题，故事讲得对不对，还是要由你判断。评测用例、评分标准、智能体实际运行的结果和检查命令，都在 [`50_evals/README.md`](./50_evals/README.md)（英文）。

---

## 常见问题

<details>
<summary><b>能做中文幻灯片吗？</b></summary>

可以，但目前只有英语和越南语有专门的标题和排版规则。中文没有专门的检查，我们也还没测试过。标题、换行和字体请自己再看一遍。
</details>

<details>
<summary><b>能用 Keynote 或 Google Slides 打开吗？</b></summary>

图表是标准的 PowerPoint 图表，但目前只在 Windows 版 PowerPoint 16 和 LibreOffice 上测试过，Keynote 和 Google Slides 还没有测试。
</details>

<details>
<summary><b>需要 API 密钥或联网吗？</b></summary>

不需要另外准备 API 密钥：技能在你现有的智能体里运行，Python 脚本在你自己的电脑上运行。只有安装时需要联网；如果你的智能体本身要联网，使用时也需要。
</details>

<details>
<summary><b>能用公司的品牌颜色和字体吗？</b></summary>

颜色可以：在 G1 告诉智能体，它会选一个品牌色作为强调色，并检查对比度。品牌字体也能用，前提是每台打开幻灯片的电脑都装了这个字体。不支持品牌的 `.potx` 模板。
</details>

<details>
<summary><b>智能体为什么问这么多问题？</b></summary>

因为它不会自己编造听众是谁、需要决定什么。每轮最多四个问题，都带有建议答案，觉得合适就直接采纳，继续往下走。
</details>

<details>
<summary><b>可以跳过某次确认吗？</b></summary>

不可以。前一步没有确认，后一步就不会运行；只有你在 G4 确认通过，幻灯片才算完成。
</details>

---

## 仓库结构

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # 给人看 / 给 AI 智能体看
├── 00_admin/               # 进度、路线图、待办、决策、约定
├── 10_sources/SOURCES.md   # 研究过的资料（笔记不公开）
├── 20_knowledge/           # 技能所依据的 93 张知识卡片
├── 30_design/              # 工作流程和各类文件的格式定义
├── 40_plugin/              # 产品本体：技能、脚本、安装程序
└── 50_evals/               # 评测用例、评分标准、测试脚本
```

如果要修改内容，请改 `20_knowledge/` 和 `30_design/`，不要改它们在 `40_plugin/` 里的副本；副本由 `50_evals/scripts/sync_plugin_resources.py` 更新。**参与开发这个仓库的 AI 智能体，请从 [`AGENTS.md`](./AGENTS.md) 开始。**

---

## 许可证与致谢

代码采用 Apache-2.0 许可（[`LICENSE`](./LICENSE)）。知识卡片、技能、规范、文档和示例采用 CC BY 4.0 许可（[`LICENSE-CONTENT`](./LICENSE-CONTENT)）。

这套方法参考了 **Cole Nussbaumer Knaflic** 和 **storytelling with data** 团队（[storytellingwithdata.com](https://www.storytellingwithdata.com/)）的书籍、文章和 *SWD + AI Primer*，其他资料来源列在 [`NOTICE`](./NOTICE) 里。知识卡片和技能的文字均由本项目自行撰写，仓库中不含原始资料的文字、图片或 PDF。本项目与 storytelling with data 没有隶属关系，也未获得其认可。
