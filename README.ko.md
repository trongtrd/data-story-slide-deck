<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="예시 슬라이드: 매장 인력을 계획과 비교한 꺾은선그래프와 직무별 막대그래프" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | **한국어** | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**보고서와 데이터로 흐름이 있는 발표 자료를 만들고, PowerPoint에서 바로 고쳐 쓰세요.**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#라이선스와-출처)

Data Story Slide Deck은 AI 에이전트에게 보고서를 슬라이드로 만들어 달라고 할 때 쓰는 스킬 7종 모음입니다. Claude Code, Codex, Antigravity, ZCode에서 쓸 수 있고, *storytelling with data*(SWD) 방식을 참고했습니다. 중간에 네 번 확인을 거치므로 내용을 직접 점검하면서 진행할 수 있습니다. 결과물은 PowerPoint 파일과 브라우저에서 볼 수 있는 HTML 버전입니다. PowerPoint의 **차트는 그림이 아니라서 데이터를 바로 수정할 수 있고**, 차트에 들어간 숫자는 모두 원본 파일과 대조합니다.

> [!NOTE]
> **`v0.2.1`은** 실제 보고서로 슬라이드를 만들면서 발견한 문제 네 가지를 고쳤습니다. HTML 버전에서 막대가 값 레이블을 가리지 않고, 클릭해서 넘겨도 차트 크기가 그대로입니다. 색과 굵은 글씨는 차트를 승인한 뒤가 아니라 승인하기 전에 검사합니다. 섹션을 통째로 빼면서 슬라이드에 담기지 않은 내용이 몇 건인지도 에이전트가 알려 줍니다. `v0.2.0`에서 달라진 점: 확정된 보고서를 결론은 그대로 둔 채 슬라이드로 옮길 수 있습니다. 차트 계획은 실제로 그려진 모습을 먼저 보고 승인할 수 있습니다. 제목과 표현, 불확실성을 다루는 방식도 더 엄격하게 검사합니다. 어디까지 테스트했는지는 [Status and limitations](./40_plugin/README.md#status-and-limitations)(영어)에 있습니다.

[시작하기](#메시지-하나로-시작하기) · [스킬 고르기](#어떤-스킬을-쓰면-될까요) · [직접 설치하기](#직접-설치하기) · [만든 이유](#왜-만들었나요) · [슬라이드 예시](#슬라이드-예시) · [작업 과정](#작업-과정) · [나에게 맞을까요?](#나에게-맞을까요) · [자주 묻는 질문](#자주-묻는-질문)

---

## 메시지 하나로 시작하기

기술을 잘 몰라도 되고, 명령어를 입력할 필요도 없습니다. 아래 메시지를 복사해 대괄호 안만 바꾼 다음 AI 에이전트에게 보내세요.

```text
https://github.com/trongtrd/data-story-slide-deck 의 README에 따라 Data Story Slide Deck 스킬을 설치해 주세요.
그다음 deck-orchestrator 스킬을 사용해 보고서 [보고서 경로]와 [폴더 경로]에 있는 분석 결과 표로 발표 자료를 만들어 주세요.
청중은 [누구]이고, 목적은 [무엇을 결정하거나 이해하게 할지]입니다.
부족한 정보는 저에게 물어보고, 단계마다 제 승인을 기다려 주세요.
```

**보고서가 이미 확정되어 결론을 바꿀 수 없다면** 이 문장도 넣어 주세요.

```text
보고서의 결론은 확정되었습니다. 결론과 숫자를 그대로 유지하고, 수정이 필요하면 먼저 저에게 확인해 주세요.
```

### 준비물

- 내 컴퓨터의 파일을 열고 명령을 실행할 수 있는 AI 에이전트. 파일을 읽지 못하는 웹 채팅으로는 사용할 수 없습니다.
- 보고서(Word, PDF 또는 텍스트)와 보고서에 쓰인 데이터 표(CSV 또는 Excel). 차트는 이 표를 바탕으로 그리므로, 슬라이드에는 파일에 있는 숫자만 들어갑니다.
- Python 3.10 이상. 설치되어 있지 않으면 에이전트가 알려 줍니다.

### 메시지를 보낸 다음에는

1. 에이전트가 스킬을 설치하고 파일을 읽습니다. 그 전에 권한을 요청할 수도 있습니다.
2. 누구에게 발표하는지, 목적이 무엇인지 몇 가지를 물어봅니다. 질문마다 추천 답변이 함께 나옵니다.
3. 청중과 목적, 이야기 흐름, 차트, 완성된 슬라이드를 차례로 보여 주며 네 번 확인을 받습니다. 괜찮으면 “승인합니다”라고 답하고, 고칠 곳이 있으면 편하게 말하면 됩니다.
4. PowerPoint 파일 `output/presentation.pptx`가 완성됩니다. 차트를 마우스 오른쪽 버튼으로 클릭하고 ‘데이터 편집’을 선택하면 숫자를 바꿀 수 있습니다.

AI 에이전트가 따라야 할 자세한 절차는 [영어판 README](./README.md#start-with-one-message)의 “For AI agents” 부분에 있습니다.

---

## 어떤 스킬을 쓰면 될까요?

**잘 모르겠다면 `deck-orchestrator`를 쓰세요.** 작업이 어디까지 됐는지 확인하고 나머지 스킬을 순서대로 불러옵니다. 특정 단계로 돌아가고 싶을 때만 다른 스킬을 직접 지정하면 됩니다. 앞 단계를 승인해야 다음 단계로 넘어갑니다.

| 스킬 | 하는 일 | 이럴 때 쓰세요 | 메시지 예시 |
|---|---|---|---|
| `deck-orchestrator` | 전체 과정을 총괄합니다 | 새로 만들거나, 하다 만 작업을 이어 갈 때 | deck-orchestrator로 [폴더]에 있는 슬라이드 작업을 이어서 해 주세요. 지금 어느 단계인지도 알려 주세요. |
| `deck-context-griller` | 1단계: 청중, 목적, 핵심 메시지를 정합니다 | 셋 중 하나라도 바뀌었을 때 | deck-context-griller를 사용해 주세요. 청중이 이사회로 바뀌었으니 청중과 목적을 다시 정리해 주세요. |
| `deck-storyline-builder` | 2단계: 슬라이드 순서와 제목을 정합니다 | 이야기 흐름이나 순서, 제목을 손보고 싶을 때 | deck-storyline-builder로 결론을 맨 앞에 두고 8장으로 줄여 주세요. |
| `deck-visual-planner` | 3단계: 슬라이드마다 알맞은 차트를 고릅니다 | 차트가 읽기 어렵거나 전하려는 내용과 맞지 않을 때 | deck-visual-planner를 사용해 주세요. 4번 슬라이드가 이해하기 어려우니 다른 차트도 보여 주세요. |
| `deck-builder` | PowerPoint 파일을 만듭니다 | 차트 계획을 승인했거나 슬라이드를 고쳐야 할 때 | deck-builder를 사용해 주세요. 차트 계획을 승인했으니 PowerPoint 파일을 만들어 주세요. |
| `deck-reviewer` | 4단계: 슬라이드를 원본 데이터와 대조합니다 | 발표하거나 자료를 보내기 전 | deck-reviewer로 슬라이드를 검토하고, 청중이 할 만한 질문도 뽑아 주세요. |
| `deck-finisher` | 레이아웃만 다듬습니다 | 내용은 괜찮은데 레이아웃이 아쉬울 때(최종 승인 전) | deck-finisher로 줄바꿈과 차트 높이를 다듬어 주세요. 글과 숫자는 그대로 두세요. |

---

## 직접 설치하기

Python 3.10 이상이 필요합니다. Microsoft PowerPoint나 LibreOffice는 없어도 되지만, 있으면 검토용 이미지까지 만들 수 있습니다. 자세한 설명과 옵션은 [`40_plugin/README.md`](./40_plugin/README.md)(영어)에 있습니다.

### 에이전트 없이 먼저 써 보기(약 1분)

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # ~/.data-story-slide-deck에 전용 Python 환경 생성
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # 함께 들어 있는 두 장짜리 예제 생성
```

`demo/output/presentation.pptx`와 HTML 버전이 만들어집니다. PowerPoint 파일을 열고 차트를 마우스 오른쪽 버튼으로 클릭한 뒤 ‘데이터 편집’을 선택하면 숫자를 바꿀 수 있습니다. PowerPoint나 LibreOffice가 있으면 이 `.pptx`에서 내보낸 검토용 이미지도 `demo/renders/`에 생깁니다. 예제는 가상의 데이터를 쓰고 승인 단계를 건너뛰지만, 실제 슬라이드를 만들 때는 네 단계를 모두 거칩니다.

### 사용 중인 에이전트에 설치하기

| 에이전트 | 설치 방법 |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace`를 실행한 뒤 `claude plugin install data-story-slide-deck@data-story-slide-deck`을 실행합니다. 주소 끝의 `#marketplace`를 빠뜨리지 마세요. 빠지면 Windows의 Claude Code가 저장소 전체를 받으려다 `EPERM` 오류를 냅니다. |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck`을 실행한 뒤 `codex plugin add data-story-slide-deck@data-story-slide-deck`을 실행합니다. 저장소를 클론해 `python 40_plugin/install.py`를 실행해도 됩니다. |
| **Antigravity** | 저장소를 클론한 뒤 `python 40_plugin/install.py`를 실행합니다. |
| **ZCode** | 저장소를 클론한 뒤 `python 40_plugin/install.py --target zcode`를 실행합니다. |

설치 프로그램은 `~/.data-story-slide-deck`에 전용 Python 환경을 만들고, 에이전트마다 정해진 위치에 스킬을 복사한 다음, 예제를 하나 만들어 잘 작동하는지 확인합니다. `--uninstall`로 제거하면 설치 프로그램이 만든 것만 지워집니다. 플러그인으로 설치했는데 Python 환경이 없다면, 처음 사용할 때 스킬이 알려 주고 만드는 방법도 안내합니다.

설치가 끝나면 [처음의 메시지](#메시지-하나로-시작하기)에서 첫 문장만 빼고 보내세요.

---

## 왜 만들었나요?

AI에게 슬라이드를 맡기면 템플릿에 글머리 기호만 나열되거나, 차트가 그림으로 들어가 고칠 수 없거나, 숫자가 원본과 달라지는 일이 많습니다. 이 스킬은 다르게 작업합니다.

| | |
|---|---|
| **나중에도 고칠 수 있는 차트** | 데이터가 들어 있는 PowerPoint 기본 차트입니다. 숫자를 바꾸면 막대 길이도 함께 바뀌고, 서식도 바꿀 수 있습니다. Windows용 PowerPoint 16에서 열고, 고치고, 저장하고, 다시 열어 본 결과, 차트 37개 모두 문제가 없었습니다. |
| **출처를 확인할 수 있는 숫자** | 차트의 모든 값은 원본 파일의 셀이나 행과 연결됩니다. 슬라이드를 만들기 전에 프로그램이 둘을 비교합니다. |
| **승인한 다음에 제작** | 승인은 네 번 합니다. 청중과 목적, 이야기 흐름, 차트 계획을 차례로 승인하고, 마지막으로 제작과 검토를 마친 슬라이드를 승인합니다. 앞 단계를 승인하지 않았거나 승인한 뒤 내용이 바뀌면 다음 단계는 실행되지 않습니다. |
| **데이터 나열이 아닌 이야기** | *storytelling with data* 방식에 따라 슬라이드마다 결론을 담은 제목을 하나씩 붙입니다. 제목만 읽어도 이야기가 이어집니다. 배경이 되는 데이터는 회색으로 두고, 눈여겨볼 곳에만 강조색을 씁니다. |
| **느낌이 아니라 프로그램으로 검사** | `validate`와 `qa`가 판정 결과를 보여 줍니다. PowerPoint가 설치된 Windows에서는 텍스트 상자를 하나씩 측정해 잘리거나 겹친 글자를 찾아냅니다. |
| **프로그램이 잡아내지 못하는 것** | 이야기가 청중에게 맞는지, 차트 안의 레이블, 이미지, Mac용 PowerPoint에서 보이는 모습은 검사하지 못합니다. 마지막 승인 단계(G4)에서 직접 확인해 주세요. |

`output/presentation.pptx`와 HTML 버전 외에 단계별 승인 기록(`context_brief.md`, `storyline.md`, `slide_spec.yaml`, `review_report_g4.md`)과 완성된 `.pptx`에서 내보낸 검토용 이미지도 함께 남습니다.

---

## 슬라이드 예시

[`50_evals/runs/`](./50_evals/runs/)에 있는 평가용 자료에서 가져온 슬라이드입니다. 상황, 회사, 숫자는 모두 가상입니다. Editorial 예시는 PowerPoint로 이미지를 내보냈습니다. 나머지는 운영체제가 달라도 자동 검사 결과를 같은 조건에서 비교할 수 있도록 LibreOffice로 내보냈습니다.

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="효과와 노력을 나란히 비교한 막대그래프 두 개와 제안 문장"><br><b>효과와 노력을 나란히 비교</b>하고 결정까지 제시</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="매장별 평가 점수를 보여 주는 히트맵 표"><br><b>히트맵 표</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="시간대별 대기 시간을 보여 주는 스트립 플롯"><br><b>스트립 플롯</b>: 점 하나가 매장 하나</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="부서별 역량 점수를 보여 주는 작은 차트 여러 개"><br><b>작은 차트 여러 개</b>: 눈금은 모두 동일</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="제품별 매출을 보여 주는 파란색 계열의 누적 막대그래프"><br><b>누적 막대그래프</b>: 파란색 계열 배색</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="베트남어 슬라이드: 협동조합 규모별로 좌우로 뻗은 누적 막대그래프"><br><b>베트남어 슬라이드</b>: 좌우로 뻗은 누적 막대그래프와 양쪽 합계</td>
  </tr>
</table>

---

## 작업 과정

```mermaid
flowchart LR
    IN["보고서와<br/>데이터"] --> G1["G1<br/>청중과 목적"]
    G1 --> G2["G2<br/>이야기 흐름"]
    G2 --> G3["G3<br/>차트 계획"]
    G3 --> G4["G4<br/>제작과 검토"]
    G4 --> OUT["슬라이드<br/>.pptx + .html"]
```

| 승인 단계 | 승인할 내용 | 파일 |
|---|---|---|
| **G1 청중과 목적** | 누가 결정하는지, 그 사람이 무엇을 해야 하는지, 핵심 메시지를 한 문장으로 정리한 Big Idea | `context_brief.md` |
| **G2 이야기 흐름** | 이야기의 전개, 그리고 결론을 담은 슬라이드별 제목 | `storyline.md` |
| **G3 차트 계획** | 슬라이드마다 차트 후보 2~3개와, 각각 무엇을 잘 보여 주고 무엇을 가리는지에 대한 설명 | `storyline.md`의 차트 계획과 `slide_spec.yaml` 초안 |
| **G4 제작과 검토** | `slide_spec.yaml`로 만들어 이미지 출력, 검토, 레이아웃 손질까지 마친 슬라이드. 마지막 결정은 사용자가 합니다 | `output/`, `renders/`, `review_report_g4.md` |

모든 단계에 네 가지 원칙이 적용됩니다.

1. **초안은 에이전트가, 결정은 사용자가 합니다.** 에이전트는 청중을 마음대로 짐작하지 않고 물어봅니다. 한 번에 최대 네 가지를 묻고, 질문마다 추천 답변을 붙입니다.
2. **모양보다 내용이 먼저입니다.** 앞 단계를 승인하지 않았거나 승인한 뒤 바뀌었다면 다음 단계는 실행되지 않습니다.
3. **결과물은 고칠 수 있습니다.** 차트는 붙여 넣은 그림이 아니라 PowerPoint 차트입니다.
4. **어느 컴퓨터에서나 쓸 수 있습니다.** 시스템 글꼴(Aptos, 없으면 Arial)을 사용합니다. 다섯 가지 배색은 색각 이상, 흑백 인쇄, 프로젝터 환경에서 테스트했습니다. 브랜드 테마와 사용자 지정 글꼴은 직접 적용하면 됩니다.

일곱 가지 스킬이 각각 하는 일은 [어떤 스킬을 쓰면 될까요?](#어떤-스킬을-쓰면-될까요)에 있습니다.

---

## 나에게 맞을까요?

| 내 상황 | 적합 여부 | 이유 |
|---|---|---|
| 보고서와 데이터로 의사 결정용 또는 사전 배포용 슬라이드를 만들어야 한다 | 적합 | 바로 이럴 때 쓰려고 만들었습니다. |
| PowerPoint에서 고칠 수 있는 차트가 필요하다 | 적합 | 데이터가 들어 있는 PowerPoint 차트입니다. |
| 슬라이드를 만들기 전에 청중과 목적, 이야기 흐름, 차트를 사람이 승인하고 싶다 | 적합 | 네 번의 승인 단계가 있고 건너뛸 수 없습니다. |
| 영어나 베트남어 슬라이드를 만든다 | 적합 | 두 언어에는 제목과 글자 배치 규칙이 있습니다. |
| 한국어, 중국어, 일본어, 스페인어, 포르투갈어 슬라이드를 만든다 | 주의 필요 | 요청할 수는 있지만 언어별 규칙과 제목 검사가 없고 테스트도 하지 않았습니다. 제목, 줄바꿈, 글꼴은 직접 확인해 주세요. |
| 브랜드 테마, 사용자 지정 글꼴, 장식용 색상이 필요하다 | 제공하지 않음 | 차분한 디자인 한 가지와 배색 다섯 가지만 제공합니다. 브랜드에 맞춘 꾸미기는 파일을 받은 뒤 직접 하면 됩니다. |
| 숫자는 있지만 대조할 원본 파일이 없다 | 부적합 | 차트의 모든 값이 원본 파일의 셀이나 행과 연결되어야 합니다. |
| 검토 없이 완성본만 받고 싶다 | 부적합 | 에이전트는 초안을 만들 뿐이고, G4에서 직접 검토해야 합니다. |
| HTML이 주된 결과물이어야 한다 | 아직은 부적합 | HTML은 보조 결과물이라 글자 배치를 덜 엄격하게 검사합니다. |

---

## 평가

영어와 베트남어로 만든 평가용 발표 자료 7개를 100점 만점으로 채점합니다. 프로그램으로 검증할 수 있는 항목만 점수에 들어갑니다. 만점은 기술적으로 문제가 없다는 뜻일 뿐, 이야기가 적절한지는 사용자가 판단해야 합니다. 평가용 자료와 채점 기준, 지금까지의 에이전트 실행 결과, 검사 명령은 [`50_evals/README.md`](./50_evals/README.md)(영어)에 있습니다.

---

## 자주 묻는 질문

<details>
<summary><b>한국어 슬라이드도 되나요?</b></summary>

요청할 수는 있습니다. 다만 제목과 글자 배치 규칙은 아직 영어와 베트남어에만 있고, 한국어는 전용 검사가 없으며 테스트도 하지 않았습니다. 제목, 줄바꿈, 글꼴은 직접 확인해 주세요.
</details>

<details>
<summary><b>Keynote나 Google Slides에서도 열리나요?</b></summary>

차트는 PowerPoint 표준 형식입니다. 다만 지금까지는 Windows용 PowerPoint 16과 LibreOffice에서만 테스트했고, Keynote와 Google Slides는 아직 테스트하지 않았습니다.
</details>

<details>
<summary><b>API 키나 인터넷 연결이 필요한가요?</b></summary>

API 키를 따로 준비할 필요는 없습니다. 스킬은 이미 쓰고 있는 에이전트 안에서, Python 스크립트는 내 컴퓨터에서 실행됩니다. 인터넷은 설치할 때, 그리고 에이전트 자체가 온라인으로 작동하는 경우에만 필요합니다.
</details>

<details>
<summary><b>회사 브랜드 색상과 글꼴을 쓸 수 있나요?</b></summary>

색상은 쓸 수 있습니다. G1에서 말해 주면 에이전트가 브랜드 색상 하나를 강조색으로 정하고 대비를 확인합니다. 글꼴은 슬라이드를 여는 모든 컴퓨터에 설치되어 있다면 쓸 수 있습니다. 브랜드 `.potx` 템플릿은 지원하지 않습니다.
</details>

<details>
<summary><b>에이전트가 왜 이렇게 많이 물어보나요?</b></summary>

청중이 누구인지, 무엇을 결정해야 하는지를 에이전트가 지어내지 않기 때문입니다. 한 번에 최대 네 가지를 묻고 추천 답변도 함께 주니, 괜찮으면 그대로 받아들이고 넘어가면 됩니다.
</details>

<details>
<summary><b>승인 단계를 건너뛸 수 있나요?</b></summary>

건너뛸 수 없습니다. 앞 단계를 승인해야 다음 단계가 실행되고, G4에서 최종 승인해야 슬라이드가 완성됩니다.
</details>

---

## 저장소 구조

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # 사용자용 / AI 에이전트용
├── 00_admin/               # 진행 상황, 로드맵, 남은 작업, 결정 사항, 규칙
├── 10_sources/SOURCES.md   # 검토한 자료 목록(메모는 비공개)
├── 20_knowledge/           # 스킬이 적용하는 지식 카드 93장
├── 30_design/              # 작업 절차와 파일 형식
├── 40_plugin/              # 제품 본체: 스킬, 스크립트, 설치 프로그램
└── 50_evals/               # 평가용 자료, 채점 기준, 테스트 스크립트
```

내용을 고칠 때는 `20_knowledge/`와 `30_design/`을 수정하고, `40_plugin/`에 있는 사본은 직접 수정하지 마세요. 사본은 `50_evals/scripts/sync_plugin_resources.py`가 갱신합니다. **이 저장소 개발에 참여하는 AI 에이전트는 [`AGENTS.md`](./AGENTS.md)부터 읽어야 합니다.**

---

## 라이선스와 출처

코드는 Apache-2.0([`LICENSE`](./LICENSE))을 따릅니다. 지식 카드, 스킬, 명세, 문서, 예제는 CC BY 4.0([`LICENSE-CONTENT`](./LICENSE-CONTENT))을 따릅니다.

작업 방식은 **Cole Nussbaumer Knaflic**과 **storytelling with data** 팀([storytellingwithdata.com](https://www.storytellingwithdata.com/))의 책과 글, *SWD + AI Primer*를 바탕으로 합니다. 그 밖의 참고 자료는 [`NOTICE`](./NOTICE)에 밝혀 두었습니다. 지식 카드와 스킬은 이 프로젝트에서 직접 쓴 것이며, 원자료의 글이나 이미지, PDF는 포함하지 않습니다. 이 프로젝트는 storytelling with data와 제휴 관계가 없고, 공식 승인이나 보증을 받은 것도 아닙니다.
