<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="サンプルスライド：店舗の人員数を計画と比べた折れ線グラフと、職種別の棒グラフ" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | **日本語** | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**レポートとデータから、筋の通ったスライドを作成。完成後も PowerPoint で編集できます。**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#ライセンスと謝辞)

Data Story Slide Deck は、AI エージェントにスライドを作ってもらうための 7 つのスキルです。Claude Code、Codex、Antigravity、ZCode に対応し、*storytelling with data*（SWD）の手法を取り入れています。途中に 4 回の確認があり、内容を見ながら進められます。できあがるのは PowerPoint ファイルと、ブラウザーで見られる HTML 版です。PowerPoint の**グラフは画像ではないため、データをそのまま編集できます**。グラフの数値は、すべて元のファイルと照合されます。

> [!NOTE]
> **`v0.2.1` では、** 実際のレポートからスライドを作ったときに見つかった 4 つの不具合を直しました。HTML 版で数値ラベルが棒に隠れなくなり、クリックで進めてもグラフの大きさが変わりません。色と太字は、グラフを承認した後ではなく承認する前にチェックします。セクションごと省いたためにスライドに載らない記述がいくつあるかも、エージェントが知らせます。`v0.2.0` の新機能：確定済みのレポートを、結論を変えずにスライドにできるようになりました。グラフ案は、実際に描いた図を見てから承認できます。タイトル、言い回し、不確実性の表し方のチェックも厳しくなりました。テスト済みの範囲は [Status and limitations](./40_plugin/README.md#status-and-limitations)（英語）にあります。

[使い始める](#メッセージを-1-つ送れば始められます) · [スキルの使い分け](#スキルの使い分け) · [インストール](#自分でインストールする場合) · [開発の理由](#このプロジェクトを作った理由) · [作例](#スライドの作例) · [作業の流れ](#作業の流れ) · [向いている使い方](#向いている使い方向かない使い方) · [よくある質問](#よくある質問)

---

## メッセージを 1 つ送れば始められます

専門知識もコマンド入力もいりません。次のメッセージをコピーし、[ ] の中を書き換えて AI エージェントに送ってください。

```text
https://github.com/trongtrd/data-story-slide-deck の README に従って、Data Story Slide Deck のスキルをインストールしてください。
次に deck-orchestrator スキルを使い、レポート [レポートのパス] と、[フォルダーのパス] にある結果の表からプレゼンテーションを作ってください。
聞き手は [誰] です。目的は [何を決めてほしいか、何を理解してほしいか] です。
足りない情報があれば質問し、各ステップで私の承認を待ってください。
```

**レポートが確定済みで、結論を変えられない場合は、** 次の文も加えてください。

```text
レポートの結論は確定しています。結論と数値は変えないでください。訂正が必要な場合は、先に私に確認してください。
```

### 用意するもの

- パソコン上のファイルを開き、コマンドを実行できる AI エージェント。手元のファイルを読めないブラウザーのチャットでは使えません。
- レポート（Word、PDF、テキスト）と、その元になった表（CSV または Excel）。グラフはこの表をもとに作るため、スライドに載せられるのは、ファイルにある数値だけです。
- Python 3.10 以降。入っていなければ、エージェントが教えてくれます。

### 送ったあとの流れ

1. エージェントがスキルをインストールし、ファイルを読み込みます。その前に許可を求められることがあります。
2. 聞き手と目的について、いくつか質問されます。どの質問にもおすすめの回答が付いています。
3. 前提（聞き手と目的）、ストーリー、グラフ、完成したスライドの順に、計 4 回、内容が提示されます。問題なければ「承認します」と返信し、直したいところがあれば普段の言葉で伝えてください。
4. PowerPoint ファイル `output/presentation.pptx` ができあがります。グラフを右クリックして「データの編集」を選ぶと、数値を変更できます。

AI エージェント向けの詳しい手順は、[英語版 README](./README.md#start-with-one-message) の「For AI agents」にあります。

---

## スキルの使い分け

**迷ったら `deck-orchestrator` で大丈夫です。** どこまで進んでいるかを確認し、ほかのスキルを順番に呼び出します。ほかのスキルを指定するのは、特定のステップに戻りたいときだけです。前のステップが承認されるまで、次には進めません。

| スキル | 役割 | こんなときに | メッセージの例 |
|---|---|---|---|
| `deck-orchestrator` | 全体の進行役 | 新しく作るとき、作りかけを再開するとき | deck-orchestrator で [フォルダー] のスライドの続きをお願いします。今どのステップかも教えてください。 |
| `deck-context-griller` | ステップ 1：聞き手、目的、いちばん伝えたいことを決める | そのどれかが変わったとき | deck-context-griller を使ってください。聞き手が取締役会に変わったので、前提を見直してください。 |
| `deck-storyline-builder` | ステップ 2：スライドの順番とタイトルを決める | 話の流れ、順番、タイトルを見直したいとき | deck-storyline-builder で、結論を最初に持ってきて 8 枚に絞ってください。 |
| `deck-visual-planner` | ステップ 3：スライドごとにグラフを選ぶ | グラフが読みにくいとき、伝えたいことと合わないとき | deck-visual-planner を使ってください。4 枚目が分かりにくいので、別のグラフ案を見せてください。 |
| `deck-builder` | PowerPoint ファイルを作る | グラフ案を承認したとき、またはスライドを直したいとき | deck-builder を使ってください。グラフ案は承認済みなので、PowerPoint ファイルを作ってください。 |
| `deck-reviewer` | ステップ 4：スライドを元データと照らし合わせる | 発表や共有の直前 | deck-reviewer でスライドを確認し、聞き手から出そうな質問も挙げてください。 |
| `deck-finisher` | レイアウトだけを整える | 内容はよいが見た目を直したいとき（最終承認の前） | deck-finisher で改行とグラフの高さを整えてください。文字と数値は変えないでください。 |

---

## 自分でインストールする場合

Python 3.10 以降が必要です。Microsoft PowerPoint か LibreOffice があれば、確認用の画像も書き出せます（なくても使えます）。詳しい説明とオプションは [`40_plugin/README.md`](./40_plugin/README.md)（英語）をご覧ください。

### エージェントなしで試す（約 1 分）

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # ~/.data-story-slide-deck に専用の Python 環境を作成
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # 付属のサンプル（スライド 2 枚）を作成
```

`demo/output/presentation.pptx` と HTML 版ができます。PowerPoint ファイルを開き、グラフを右クリックして「データの編集」を選ぶと、数値を変更できます。PowerPoint か LibreOffice が入っていれば、この `.pptx` から書き出した確認用の画像も `demo/renders/` に保存されます。サンプルは架空のデータを使い、承認の手順を省いています。ご自身のスライドを作るときは、4 回の確認をすべて行います。

### お使いのエージェントに入れる

| エージェント | インストール方法 |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` を実行し、続けて `claude plugin install data-story-slide-deck@data-story-slide-deck` を実行します。末尾の `#marketplace` は省かないでください。省くと、Windows の Claude Code ではリポジトリ全体を取得しようとして `EPERM` エラーになります。 |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` を実行し、続けて `codex plugin add data-story-slide-deck@data-story-slide-deck` を実行します。リポジトリをクローンして `python 40_plugin/install.py` を実行する方法もあります。 |
| **Antigravity** | リポジトリをクローンして `python 40_plugin/install.py` を実行します。 |
| **ZCode** | リポジトリをクローンして `python 40_plugin/install.py --target zcode` を実行します。 |

インストーラーは `~/.data-story-slide-deck` に専用の Python 環境を作り、各エージェントが読み込む場所にスキルをコピーしてから、サンプルを作って動作を確かめます。`--uninstall` で削除されるのは、インストーラーが作ったものだけです。プラグインとして入れた場合、Python 環境がなければ、最初に使うときにスキルが作り方を案内します。

インストールが済んだら、[最初のメッセージ](#メッセージを-1-つ送れば始められます)から先頭の一文を除いて送ってください。

---

## このプロジェクトを作った理由

AI にスライドを頼むと、テンプレートに箇条書きを並べただけのもの、画像なので直せないグラフ、元の資料と合わない数値が返ってくることがよくあります。このスキルは、そこを変えるために作りました。

| | |
|---|---|
| **グラフをあとから直せる** | PowerPoint 標準のグラフで、データも中に入っています。数値を変えれば棒の長さも変わり、見た目も調整できます。Windows 版 PowerPoint 16 で開く、編集する、保存する、開き直すという操作を試し、37 個のグラフすべてで問題は起きませんでした。 |
| **数値の出どころが分かる** | グラフの値は、どれも元ファイルのセルか行にひも付いています。スライドを作る前に、プログラムが両者を照合します。 |
| **承認してから作る** | 確認は 4 回あります。前提、ストーリー、グラフ案、そして完成してチェックを終えたスライドです。前のステップが未承認のとき、または承認後に変更されたときは、次のステップは動きません。 |
| **データの羅列ではなく、ストーリー** | *storytelling with data* の手法に沿って、1 枚ごとに結論を述べるタイトルを付けます。タイトルだけを追っても話が通じます。補足のデータは灰色にし、注目してほしいところだけに色を使います。 |
| **感覚ではなくプログラムで確認** | `validate` と `qa` が判定結果を表示します。PowerPoint の入った Windows では、テキストボックスを 1 つずつ測定し、文字切れや重なりを見つけます。 |
| **プログラムでは分からないこと** | 聞き手に合ったストーリーかどうか、グラフ内のラベル、画像、Mac 版 PowerPoint での表示は確認できません。最後の確認（G4）で、ご自身の目で見てください。 |

`output/presentation.pptx` と HTML 版のほかに、各ステップの承認記録（`context_brief.md`、`storyline.md`、`slide_spec.yaml`、`review_report_g4.md`）と、完成した `.pptx` から書き出した確認用の画像も残ります。

---

## スライドの作例

[`50_evals/runs/`](./50_evals/runs/) にある評価用スライドの一部です。場面、会社、数値はすべて架空のものです。Editorial の作例は PowerPoint で画像にしています。ほかは LibreOffice で書き出し、どの OS でも自動テストの結果を同じ条件で比べられるようにしています。

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="効果と手間を並べた 2 つの棒グラフと、提案を示す一文"><br><b>効果と手間を並べて比較</b>し、提案も示す</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="店舗の評価をまとめたヒートマップ表"><br><b>ヒートマップ表</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="時間帯別の待ち時間を示すストリッププロット"><br><b>ストリッププロット</b>：点 1 つが 1 店舗</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="部署別の能力スコアを示す小さなグラフの一覧"><br><b>小さなグラフの一覧</b>：目盛りは共通</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="製品別の売上を示す、青系の配色の積み上げ縦棒グラフ"><br><b>積み上げ縦棒グラフ</b>：青系の配色</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="ベトナム語のスライド。協同組合の規模別に左右へ伸びる積み上げ横棒グラフ"><br><b>ベトナム語のスライド</b>：左右に伸びる積み上げ横棒グラフと、両側の合計</td>
  </tr>
</table>

---

## 作業の流れ

```mermaid
flowchart LR
    IN["レポートと<br/>データ"] --> G1["G1<br/>前提"]
    G1 --> G2["G2<br/>ストーリー"]
    G2 --> G3["G3<br/>グラフ案"]
    G3 --> G4["G4<br/>作成と確認"]
    G4 --> OUT["スライド<br/>.pptx + .html"]
```

| 確認 | 承認する内容 | ファイル |
|---|---|---|
| **G1 前提** | 誰が決めるのか、その人に何をしてほしいのか、いちばん伝えたいことを一文にまとめた Big Idea | `context_brief.md` |
| **G2 ストーリー** | 話の流れと、結論を述べる各スライドのタイトル | `storyline.md` |
| **G3 グラフ案** | スライドごとに 2〜3 案。それぞれ何が見えやすく、何が見えにくくなるかの説明付き | `storyline.md` のグラフ案と、`slide_spec.yaml` の下書き |
| **G4 作成と確認** | `slide_spec.yaml` から作り、画像化、チェック、レイアウト調整まで終えたスライド。最後に決めるのはあなたです | `output/`、`renders/`、`review_report_g4.md` |

全体を通して、4 つの原則があります。

1. **エージェントが下書きし、あなたが決める。** 聞き手のことを勝手に想像せず、必ず質問します。質問は 1 回につき 4 つまでで、どれにもおすすめの回答が付いています。
2. **見た目より先に中身を固める。** 前のステップが未承認か、承認後に変更されていれば、次へは進みません。
3. **完成後も編集できる。** グラフは貼り付けた画像ではなく、PowerPoint のグラフです。
4. **どのパソコンでも使える。** フォントは標準のもの（Aptos、なければ Arial）を使います。5 種類の配色は、色覚の多様性、白黒印刷、プロジェクターでの見え方を確かめてあります。ブランドのテーマや独自フォントは、必要に応じてご自身で設定してください。

7 つのスキルの役割は[スキルの使い分け](#スキルの使い分け)にまとめています。

---

## 向いている使い方、向かない使い方

| やりたいこと | 向いているか | 理由 |
|---|---|---|
| レポートとデータから、意思決定や事前配布のためのスライドを作りたい | 向いている | まさにこのためのスキルです。 |
| PowerPoint で編集できるグラフがほしい | 向いている | データの入った PowerPoint のグラフです。 |
| スライドができる前に、前提、ストーリー、グラフを人が承認したい | 向いている | 4 回の確認があり、飛ばすことはできません。 |
| 英語かベトナム語のスライドを作りたい | 向いている | この 2 言語にはタイトルと文字組みのルールがあります。 |
| 日本語、中国語、韓国語、スペイン語、ポルトガル語のスライドを作りたい | 注意が必要 | 作成を依頼することはできますが、言語ごとのルールもタイトルのチェックもなく、動作も確かめていません。タイトル、改行、フォントはご自身で確認してください。 |
| ブランドのテーマ、独自フォント、装飾的な色を使いたい | 対象外 | 用意しているのは落ち着いたデザイン 1 種類と配色 5 種類です。ブランドに合わせた装飾は、完成したファイルに加えてください。 |
| 数値はあるが、照合できる元ファイルがない | 向かない | グラフの値は、すべて元ファイルのセルか行にひも付ける必要があります。 |
| 確認せずに完成品だけを受け取りたい | 向かない | エージェントが作るのは下書きです。G4 で必ず見ていただきます。 |
| HTML をメインの成果物にしたい | まだ向かない | HTML は補助的なもので、文字組みのチェックも緩めです。 |

---

## 評価

英語とベトナム語の評価用スライド 7 本を、100 点満点で採点しています。点が付くのは、プログラムで確かめられる項目だけです。満点でも、分かるのは技術的に問題がないことまでで、ストーリーが適切かどうかはご自身の判断になります。評価用スライド、採点基準、これまでのエージェントの実行結果、チェック用のコマンドは [`50_evals/README.md`](./50_evals/README.md)（英語）にあります。

---

## よくある質問

<details>
<summary><b>日本語のスライドも作れますか？</b></summary>

作成を依頼することはできますが、タイトルや文字組みのルールがあるのは今のところ英語とベトナム語だけです。日本語向けのチェックはなく、動作も確かめていません。タイトル、改行、フォントはご自身で確認してください。
</details>

<details>
<summary><b>Keynote や Google スライドで開けますか？</b></summary>

グラフは PowerPoint の標準形式ですが、これまでに試したのは Windows 版 PowerPoint 16 と LibreOffice だけです。Keynote と Google スライドは未確認です。
</details>

<details>
<summary><b>API キーやインターネット接続は必要ですか？</b></summary>

API キーを新たに用意する必要はありません。スキルはお使いのエージェントの中で、Python スクリプトはお使いのパソコンで動きます。インターネットが必要なのはインストールのときと、エージェント自体がオンラインで動く場合だけです。
</details>

<details>
<summary><b>会社のブランドカラーやフォントを使えますか？</b></summary>

色は使えます。G1 で伝えると、エージェントがブランドカラーの 1 つを強調色にして、コントラストを確かめます。フォントは、スライドを開くすべてのパソコンに入っていれば使えます。ブランドの `.potx` テンプレートには対応していません。
</details>

<details>
<summary><b>なぜこんなに質問されるのですか？</b></summary>

聞き手が誰で、何を決める必要があるのかを、エージェントが勝手に決めないようにしているためです。質問は 1 回につき 4 つまでで、おすすめの回答も付いています。それでよければ、そのまま次へ進めます。
</details>

<details>
<summary><b>確認を飛ばせますか？</b></summary>

飛ばせません。前のステップが承認されるまで次は動かず、G4 で承認した時点でスライドは完成となります。
</details>

---

## リポジトリの構成

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # 利用者向け / AI エージェント向け
├── 00_admin/               # 進捗、ロードマップ、残作業、決定事項、規約
├── 10_sources/SOURCES.md   # 調べた資料の一覧（メモは非公開）
├── 20_knowledge/           # スキルのもとになる 93 枚の知識カード
├── 30_design/              # 作業手順と各ファイルの形式
├── 40_plugin/              # 製品本体：スキル、スクリプト、インストーラー
└── 50_evals/               # 評価用スライド、採点基準、テスト用スクリプト
```

内容を変更するときは `20_knowledge/` と `30_design/` を編集し、`40_plugin/` にあるコピーは直接編集しないでください。コピーは `50_evals/scripts/sync_plugin_resources.py` で更新します。**このリポジトリの開発に加わる AI エージェントは、[`AGENTS.md`](./AGENTS.md) から読み始めてください。**

---

## ライセンスと謝辞

コードは Apache-2.0（[`LICENSE`](./LICENSE)）、知識カード、スキル、仕様、ドキュメント、サンプルは CC BY 4.0（[`LICENSE-CONTENT`](./LICENSE-CONTENT)）で公開しています。

手法は、**Cole Nussbaumer Knaflic** 氏と **storytelling with data** チーム（[storytellingwithdata.com](https://www.storytellingwithdata.com/)）の書籍、記事、*SWD + AI Primer* をもとにしています。そのほかの参考資料は [`NOTICE`](./NOTICE) に記載しています。知識カードとスキルはこのプロジェクトが独自の言葉で書いたもので、元の資料の文章、画像、PDF は含みません。storytelling with data との提携関係はなく、公認も受けていません。
