<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="サンプルスライド：店舗の人員と計画を比べた折れ線グラフと、職種別の棒グラフ" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | **日本語** | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**レポートとデータを、ストーリーのある編集可能なスライドに。**

AI エージェント（Claude Code、Codex、Antigravity、ZCode）向けの 7 つのスキルです。*storytelling with data*（SWD）の考え方に沿っています。エージェントは 4 回止まり、あなたの承認を待ちます。完成するのは PowerPoint ファイルで、**グラフはデータを編集できるネイティブ形式**です。グラフの数値はすべて、あなたのファイルと照合されます。

このページは日本語の要約版です。正式な内容は[英語版](./README.md)をご覧ください。

## メッセージを 1 つ送るだけで始められます

技術的な知識もコマンド入力も必要ありません。次のメッセージをコピーし、[ ] の中を書き換えて、お使いの AI エージェントに送ってください。

```text
https://github.com/trongtrd/data-story-slide-deck の README に従って、Data Story Slide Deck のスキルをインストールしてください。
次に deck-orchestrator スキルを使い、レポート [レポートのパス] と結果の表 [フォルダーのパス] からプレゼンテーションを作ってください。
聞き手は [誰] です。目的は [何を決めてほしいか、何を理解してほしいか] です。
足りない情報は質問し、各ステップで私の承認を待ってください。
```

**レポートは確定済みですか？** 結論を変えてはいけない場合は、次の一文を加えてください。

```text
レポートの結論は確定しています。結論と数値はそのまま残し、訂正する前に必ず私に確認してください。
```

### 必要なもの

- パソコン上のファイルを開き、コマンドを実行できる AI エージェント。ファイルにアクセスできないチャットサイトでは使えません。
- レポート（Word、PDF、テキスト）と、その元になった表（CSV または Excel）。グラフはこの表から作られます。
- Python 3.10 以降。入っていない場合は、エージェントがお知らせします。

### その後の流れ

1. エージェントがスキルをインストールし、ファイルを読みます。先に許可を求めることがあります。
2. 聞き手と目的について、推奨回答つきの質問をいくつかします。
3. 背景、ストーリー、グラフ、完成したスライドの 4 回、確認のために止まります。「承認します」と返信するか、直したい点をそのまま伝えてください。
4. PowerPoint ファイル `output/presentation.pptx` が届きます。グラフをクリックするとデータを編集できます。

## どのスキルをいつ使うか

**迷ったら `deck-orchestrator` を使ってください。** 進み具合を確認し、ほかのスキルを順番に呼び出します。特定のステップに戻りたいときだけ、ほかのスキルを指定します。各ステップには、前のステップの承認が必要です。

| スキル | 役割 | 使う場面 | メッセージの例 |
|---|---|---|---|
| `deck-orchestrator` | 全体の進行 | 作り始めるとき、途中から再開するとき | deck-orchestrator で [フォルダー] のスライドの続きを進めて、今どのステップか教えてください。 |
| `deck-context-griller` | ステップ 1：聞き手、目的、中心メッセージ | 聞き手、目的、中心メッセージが変わったとき | deck-context-griller を使ってください。聞き手が取締役会に変わったので、背景を更新してください。 |
| `deck-storyline-builder` | ステップ 2：スライドの順序とタイトル | ストーリー、順序、タイトルを直したいとき | deck-storyline-builder を使い、結論を最初に置いて 8 枚に減らしてください。 |
| `deck-visual-planner` | ステップ 3：各スライドのグラフ | グラフが読みにくい、または内容に合わないとき | deck-visual-planner を使ってください。4 枚目が分かりにくいので、別のグラフ案を見せてください。 |
| `deck-builder` | PowerPoint ファイルの作成 | グラフ案を承認した後、またはスライドを修正するとき | deck-builder を使ってください。グラフ案は承認済みなので、PowerPoint ファイルを作ってください。 |
| `deck-reviewer` | ステップ 4：データとの照合 | 発表や送付の前 | deck-reviewer でスライドを確認し、聞き手から出そうな質問を挙げてください。 |
| `deck-finisher` | レイアウトだけの調整 | 内容はよいがレイアウトを直したいとき（最終承認の前） | deck-finisher で改行とグラフの高さを整えてください。文字と数値は変えないでください。 |

## 自分でインストールする

Python 3.10 以降が必要です。PowerPoint または LibreOffice は任意で、確認用の画像を作るときに使います。

| エージェント | インストール方法 |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` 続けて `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` 続けて `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | リポジトリをクローンしてから `python 40_plugin/install.py` |
| **ZCode** | リポジトリをクローンしてから `python 40_plugin/install.py --target zcode` |

インストール後、上のメッセージを最初の一文を除いて送ってください。

## スライドの言語について

タイトルと文字組みのルールがあるのは、英語とベトナム語だけです。日本語のスライドも依頼できますが、専用のチェックはなく、テストもしていません。タイトル、改行、フォントはご自身で確認してください。

ギャラリー、評価、よくある質問、テスト済みと未テストの項目は[英語版](./README.md)にあります。

## ライセンス

コードは Apache-2.0、コンテンツは CC BY 4.0 です。**storytelling with data** の手法を参考にしていますが、提携関係はなく、公認も受けていません。詳しくは [`NOTICE`](./NOTICE) をご覧ください。
