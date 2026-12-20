<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="示例幻灯片：门店人员与计划对比的折线图，旁边是按岗位划分的条形图" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | **简体中文** | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**把报告和数据变成有故事、仍可编辑的幻灯片。**

这是一套供 AI 智能体（Claude Code、Codex、Antigravity、ZCode）使用的七个技能，采用 *storytelling with data*（SWD）的方法。智能体会停下来四次，等您确认。最终得到一个 PowerPoint 文件，其中的**图表是原生图表，数据可以编辑**；图表上的每个数字都会与您的文件核对。

本页是简明中文版，完整内容以[英文版](./README.md)为准。

## 发一条消息就能开始

您不需要了解技术细节，也不用输入任何命令。复制下面的消息，填好方括号里的内容，发给您的 AI 智能体：

```text
请按照 README 的说明，从 https://github.com/trongtrd/data-story-slide-deck 安装 Data Story Slide Deck 技能。
然后使用 deck-orchestrator 技能，根据我的报告 [报告的路径] 和结果表格 [文件夹的路径] 制作演示文稿。
听众是 [谁]。目的是 [希望他们决定或了解什么]。
缺少信息时请问我，每一步都等我确认后再继续。
```

**报告已经定稿？** 如果结论不能改动，请再加一句：

```text
报告的结论已经确定。请保留结论和数字，任何更正都先问我。
```

### 您需要准备

- 一个能在您的电脑上打开文件、运行命令的 AI 智能体。无法访问您文件的聊天网页不够用。
- 报告（Word、PDF 或文本）以及报告背后的数据表（CSV 或 Excel）。图表根据这些表格绘制。
- Python 3.10 或更高版本。如果没有安装，智能体会告诉您。

### 接下来会发生什么

1. 智能体安装技能并阅读您的文件，可能会先请您授权。
2. 它会问几个关于听众和目的的问题，每个问题都附有建议答案。
3. 它会停下来四次，请您查看：背景、故事线、图表、完成的幻灯片。回复“同意”，或直接说明要改什么。
4. 您会得到 PowerPoint 文件 `output/presentation.pptx`。点击任意图表即可编辑数据。

## 什么时候用哪个技能

**不确定就用 `deck-orchestrator`。** 它会判断进度，并依次调用其他技能。只有想回到某一步时，才需要指定其他技能。每一步都要求前面的步骤已经确认。

| 技能 | 作用 | 什么时候用 | 示例消息 |
|---|---|---|---|
| `deck-orchestrator` | 管理整个流程 | 开始制作，或继续未完成的幻灯片 | 用 deck-orchestrator 继续 [文件夹] 里的幻灯片，告诉我现在到哪一步了。 |
| `deck-context-griller` | 第 1 步：听众、目的和核心信息 | 听众、目的或核心信息有变化 | 用 deck-context-griller。听众改为董事会，请更新背景。 |
| `deck-storyline-builder` | 第 2 步：幻灯片的顺序和标题 | 需要调整故事、顺序或标题 | 用 deck-storyline-builder。把结论放在最前面，压缩到 8 页。 |
| `deck-visual-planner` | 第 3 步：为每页选择图表 | 图表不易看懂，或与信息不符 | 用 deck-visual-planner。第 4 页不好懂，请给我其他图表方案。 |
| `deck-builder` | 生成 PowerPoint 文件 | 图表方案已确认，或某页需要修正 | 用 deck-builder。我已确认图表方案，请生成 PowerPoint 文件。 |
| `deck-reviewer` | 第 4 步：对照数据检查幻灯片 | 准备演示或发送之前 | 用 deck-reviewer。请检查幻灯片，并列出听众可能提出的问题。 |
| `deck-finisher` | 只调整版式 | 内容没问题但版式不理想，且您尚未最终确认 | 用 deck-finisher。优化换行和图表高度，不要改动文字和数字。 |

## 自行安装

需要 Python 3.10 或更高版本。PowerPoint 或 LibreOffice 为可选项，用于生成检查图片。

| 智能体 | 安装命令 |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` 然后执行 `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` 然后执行 `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | 先克隆仓库，再执行 `python 40_plugin/install.py` |
| **ZCode** | 先克隆仓库，再执行 `python 40_plugin/install.py --target zcode` |

安装后，发送上面的消息即可，去掉第一句。

## 关于幻灯片的语言

标题和排版规则目前只覆盖英文和越南文。您可以要求制作中文幻灯片，但没有专门的语言检查，也尚未测试。请自行检查标题、换行和字体。

图库、评估、常见问题以及已测试和未测试的内容，见[英文版](./README.md)。

## 许可

代码采用 Apache-2.0，内容采用 CC BY 4.0。本项目借鉴 **storytelling with data** 的方法，但与其没有关联，也未获其认可。详见 [`NOTICE`](./NOTICE)。
