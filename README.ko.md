<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="예시 슬라이드: 매장 인력과 계획을 비교한 선 그래프와 직무별 막대그래프" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | **한국어** | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**보고서와 데이터를 이야기가 있는, 편집 가능한 슬라이드로.**

AI 에이전트(Claude Code, Codex, Antigravity, ZCode)를 위한 일곱 가지 스킬이며, *storytelling with data*(SWD) 방식을 따릅니다. 에이전트는 네 번 멈추고 여러분의 승인을 기다립니다. 결과물은 PowerPoint 파일이고, **차트는 데이터를 편집할 수 있는 기본 차트**입니다. 차트의 모든 숫자는 여러분의 파일과 대조합니다.

이 문서는 한국어 요약본입니다. 전체 내용은 [영어판](./README.md)을 기준으로 합니다.

## 메시지 하나로 시작하기

기술 지식이나 명령어 입력은 필요 없습니다. 아래 메시지를 복사해 대괄호 안을 채운 뒤 AI 에이전트에게 보내세요.

```text
https://github.com/trongtrd/data-story-slide-deck 의 README에 따라 Data Story Slide Deck 스킬을 설치해 주세요.
그다음 deck-orchestrator 스킬을 사용해 보고서 [보고서 경로]와 결과표 [폴더 경로]로 발표 자료를 만들어 주세요.
청중은 [누구]이고, 목적은 [무엇을 결정하거나 이해하게 할지]입니다.
부족한 정보는 저에게 물어보고, 단계마다 제 승인을 기다려 주세요.
```

**보고서가 확정되었나요?** 결론이 바뀌면 안 된다면 다음 문장을 추가하세요.

```text
보고서의 결론은 확정되었습니다. 결론과 숫자를 그대로 유지하고, 수정하기 전에 먼저 저에게 물어보세요.
```

### 준비물

- 컴퓨터의 파일을 열고 명령을 실행할 수 있는 AI 에이전트. 파일에 접근할 수 없는 채팅 웹사이트로는 부족합니다.
- 보고서(Word, PDF 또는 텍스트)와 그 근거가 되는 표(CSV 또는 Excel). 차트는 이 표로 그립니다.
- Python 3.10 이상. 설치되어 있지 않으면 에이전트가 알려 줍니다.

### 이후 진행 과정

1. 에이전트가 스킬을 설치하고 파일을 읽습니다. 먼저 권한을 요청할 수 있습니다.
2. 청중과 목적에 대해 추천 답변이 달린 질문을 몇 가지 합니다.
3. 배경, 이야기 흐름, 차트, 완성된 슬라이드를 보여 주며 네 번 멈춥니다. “승인합니다”라고 답하거나 고칠 점을 편하게 말하세요.
4. PowerPoint 파일 `output/presentation.pptx`를 받습니다. 차트를 클릭하면 데이터를 편집할 수 있습니다.

## 어떤 스킬을 언제 쓸까요

**잘 모르겠다면 `deck-orchestrator`를 쓰세요.** 진행 상태를 확인하고 다른 스킬을 순서대로 불러옵니다. 특정 단계로 돌아가고 싶을 때만 다른 스킬을 지정하세요. 각 단계는 앞 단계가 승인되어 있어야 합니다.

| 스킬 | 역할 | 사용할 때 | 메시지 예시 |
|---|---|---|---|
| `deck-orchestrator` | 전체 과정 진행 | 새로 시작하거나 중단한 작업을 이어 갈 때 | deck-orchestrator로 [폴더]의 슬라이드를 이어서 작업하고, 지금 어느 단계인지 알려 주세요. |
| `deck-context-griller` | 1단계: 청중, 목적, 핵심 메시지 | 청중, 목적 또는 핵심 메시지가 바뀌었을 때 | deck-context-griller를 사용해 주세요. 청중이 이사회로 바뀌었으니 배경을 수정해 주세요. |
| `deck-storyline-builder` | 2단계: 슬라이드 순서와 제목 | 이야기, 순서 또는 제목을 고칠 때 | deck-storyline-builder로 결론을 맨 앞에 두고 8장으로 줄여 주세요. |
| `deck-visual-planner` | 3단계: 슬라이드별 차트 | 차트가 읽기 어렵거나 메시지와 맞지 않을 때 | deck-visual-planner를 사용해 주세요. 4번 슬라이드가 어려우니 다른 차트 안을 보여 주세요. |
| `deck-builder` | PowerPoint 파일 제작 | 차트 계획을 승인했거나 슬라이드를 고쳐야 할 때 | deck-builder를 사용해 주세요. 차트 계획을 승인했으니 PowerPoint 파일을 만들어 주세요. |
| `deck-reviewer` | 4단계: 데이터와 대조 검토 | 발표하거나 보내기 전 | deck-reviewer로 슬라이드를 검토하고 청중이 할 만한 질문을 알려 주세요. |
| `deck-finisher` | 레이아웃만 조정 | 내용은 좋지만 레이아웃이 아쉬울 때(최종 승인 전) | deck-finisher로 줄바꿈과 차트 높이를 다듬어 주세요. 글과 숫자는 바꾸지 마세요. |

## 직접 설치하기

Python 3.10 이상이 필요합니다. PowerPoint나 LibreOffice는 선택 사항이며, 검토용 이미지를 만들 때 사용합니다.

| 에이전트 | 설치 방법 |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` 이어서 `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` 이어서 `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | 저장소를 복제한 다음 `python 40_plugin/install.py` |
| **ZCode** | 저장소를 복제한 다음 `python 40_plugin/install.py --target zcode` |

설치한 뒤 위 메시지에서 첫 문장만 빼고 보내세요.

## 슬라이드 언어

제목과 글자 배치 규칙은 영어와 베트남어에만 있습니다. 한국어 슬라이드를 요청할 수는 있지만 전용 검사가 없고 아직 테스트하지 않았습니다. 제목, 줄바꿈, 글꼴을 직접 확인하세요.

갤러리, 평가, 자주 묻는 질문, 테스트한 항목과 하지 않은 항목은 [영어판](./README.md)에 있습니다.

## 라이선스

코드는 Apache-2.0, 콘텐츠는 CC BY 4.0입니다. **storytelling with data**의 방식을 바탕으로 하지만 제휴 관계가 아니며 보증을 받지 않았습니다. 자세한 내용은 [`NOTICE`](./NOTICE)를 보세요.
