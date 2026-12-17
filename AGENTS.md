# AGENTS.md

## 1. Project Core（プロジェクト地図と絶対制約）

### プロジェクト概要
- **名称**：ゼロから合格！高校生のための日商簿記2級 完全独学テキスト＆問題集
- **種別**：静的 HTML5 / CSS3 / Vanilla JS（ES5）学習教材Webアプリ ＋ Python 製 PDFビルド＆会計・印刷レイアウト自動検証パイプライン
- **特徴**：外部CDN・外部API・バックエンドサーバーに一切依存せずオフライン完結で動作し、同一HTMLソースからブラウザ対話学習とA4縦・A4横混在の高品位PDF出力を両立する。

### ディレクトリ構成
```text
.
├── index.html                   # 学習ポータル（全29単元の目次・進捗トラッカー・PDFリンク）
├── chapters/                    # 本編テキスト HTML（00_guide.html 〜 24_ind_hq_factory_fs.html：全25章）
├── workbook/                    # 別冊教材 HTML（仕訳100本ノック・チートシート・模擬試験2回：全4冊）
├── assets/
│   ├── css/
│   │   ├── textbook.css         # 共通デザインシステム＆A4縦印刷スタイル（全12標準コンポーネント）
│   │   └── print-landscape.css  # ワイド帳表用 A4横（@page landscape-page）切替スタイル
│   └── js/
│       └── study-helper.js      # 解答開閉トグル＆学習進捗チェックリスト（localStorage）
├── specs/
│   ├── design-system-spec.md    # 教材執筆ルール・章スケルトン・全12標準コンポーネントHTML仕様書
│   ├── curriculum-master.json   # 全29単元のカリキュラム定義・標準勘定科目マスター（Pythonスクリプトが参照）
│   └── component-showcase.html  # 標準コンポーネントの実装見本ショーケース
├── scripts/
│   ├── build_pdfs.py            # Headless Chrome/Edge + PyMuPDF による単元別＆合本PDF生成スクリプト
│   ├── verify_accounting.py     # 仕訳の貸借一致・T勘定合計・廃止論点混入・模試配点の自動検証スクリプト
│   └── verify_html_print.py     # HTML構造・相対リンク・A4印刷寸法・描画はみ出し・改ページの自動検証スクリプト
├── pdf/                         # ビルド生成物（合本PDF＋individual/*.pdf ※.gitignore によりGit管理除外）
└── docs/                        # プロジェクト仕様・設計判断・検証手順ドキュメント
```

### 詳細ドキュメント参照先
- 実装機能・画面・パイプライン仕様：[docs/SPEC.md](docs/SPEC.md)
- 設計判断ログ・Non-Goals・技術負債バックログ：[docs/DECISIONS.md](docs/DECISIONS.md)
- 非破壊スモークテスト・自動検証手順：[docs/VERIFY.md](docs/VERIFY.md)
- 教材執筆＆コンポーネント詳細仕様：[specs/design-system-spec.md](specs/design-system-spec.md) / [specs/curriculum-master.json](specs/curriculum-master.json)

### 絶対禁止事項（Guardrails）
1. **シークレット・個人パス直書き厳禁**：APIキー・トークン・パスワードおよびローカルPC固有の絶対パス（`C:\Users\<ユーザー名>\...` 等）をソースコード、設定、ドキュメント、`README*` に絶対に含めない。
2. **公開クリーン原則**：リポジトリ内に `.agents/` フォルダや環境依存フック設定を作成しない。
3. **会計整合性と現行出題区分の厳守**：
   - `.journal-entry` 内の仕訳は必ず **借方合計 ＝ 貸方合計** を一致させ、未確定のプレースホルダ（`xxx`, `○○`, `?`, `TBD` 等）を絶対に使用しない。
   - 旧出題範囲の廃止論点（割賦販売・試用販売・委託販売・未着品、三伝票制・五伝票制、大陸式決算法、偶発債務の対照勘定法・評価勘定法）を混入させない。
4. **Non-Goals の再実装禁止**：[docs/DECISIONS.md](docs/DECISIONS.md) に記載された「実装しない方針（Non-Goals）」を承認なしに実装しない。
5. **`specs/` マスター構造の破壊禁止**：`specs/curriculum-master.json` や `specs/component-showcase.html` は `scripts/*.py` および `index.html` から直接参照されるため、パスやJSONスキーマを無断で変更・移動しない。

---

## 2. Coding & UI Conventions（現行基準として凍結した規約）

### 命名規則
- **HTMLファイル名**：
  - 本編：`chapters/{2桁連番}_{区分}_{snake_case}.html`（Part 0〜1 は `00`〜`06`、Part 2〜3 商業簿記は `07_com_*`〜`16_com_*`、Part 4〜5 工業簿記は `17_ind_*`〜`24_ind_*`）
  - 別冊：`workbook/{snake_case}.html`
  - **ID完全一致ルール**：HTMLファイル名（拡張子を除く stem）＝ `specs/curriculum-master.json` の `id` ＝ `index.html` の `data-chapter-id` ＝ 各単元ページの `data-mark-complete` 属性値 を必ず一致させる。
- **CSS**：`kebab-case`（例：`.journal-entry`, `.t-account`, `.callout-trap`, `.is-open`）。色定義は `:root` のCSSカスタムプロパティ（`--color-asset` 等）を使用する。
- **JavaScript**：バンドラ不要の ES5 即時関数（IIFE・`"use strict"`・`var`・`camelCase` 関数名、定数は `UPPER_SNAKE_CASE`）。
- **Python**：Python 3.10+ 準拠、`from __future__ import annotations`、`snake_case` 関数・変数、`UPPER_SNAKE_CASE` 定数、`pathlib.Path` による相対パス解決。

### 状態管理の正本
- **学習進捗データ**：ブラウザ `window.localStorage` の単一キー `"boki2_textbook_progress_v1"` のみを正本とし、`{ "<chapter_id>": true }` 形式のJSONオブジェクトで保存・更新する（`assets/js/study-helper.js` が一元管理）。
- **解答表示状態**：永続化せず、DOM上の `.answer-body` に対する `.is-open` クラスの着脱およびトリガーボタン `.answer-toggle` の `aria-expanded`（`"true"` / `"false"`）で管理する。PDF印刷時は `@media print` ルールによりJS状態に関わらず全件自動展開される。

### UIトーン・組版基準
- **文言トーン**：簿記知識ゼロの高校生が独学で読み進められる親しみやすい丁寧語（「です・ます」調）。各章冒頭に高校生活（文化祭・部活・アルバイト等）を題材とした `.story-intro` を置く。
- **5要素カラー＆白黒印刷対応バッジ**：勘定科目には原則として `<span class="badge badge-asset">[資]</span>` / `[負]` / `[純]` / `[収]` / `[費]` を付与し、モノクロ印刷時も識別可能にする。
- **金額・控除表記**：金額は半角数字＋3桁カンマ区切りに `class="yen"` を付与（`tabular-nums` 右揃え）。評価勘定等の控除表示は `class="yen contra-amount"` と `△` を併用する。
- **印刷・改ページ制約**：
  - ワイド帳表（`.worksheet-8col`, `.fs-ss`, `.consolidation-ws`）は見出し（`<h2>`/`<h3>`）ごと必ず `<section class="landscape-section">` の内側に配置する。
  - `.exercises-section`（演習問題）と `.answers-section`（解答・解説）は `break-before: page` により必ず別ページへ分離する。

### ファイルサイズと構造方針
- Pythonスクリプト・JS・補助CSSは **300行前後** を目安に責務を明確に保つ。
- `chapters/*.html` および `workbook/*.html` は **1単元＝1ファイル単一完結仕様** のため 300行超を許容する。ただし本編全25章は必ず標準7セクション順序（`nav.chapter-nav` → `header.chapter-header`/`.objectives-box` → `.story-intro` → 本文・図解・`.example-card` → `.callout-box` → `.summary-card` → `.exercises-section` → `.answers-section`）を厳守する。

### 既存コードの外れ値メモ（新規作成・改修時に模倣しない箇所）
- 一部HTML（`chapters/06_worksheet_fs_3kyu.html`、`workbook/*.html`、`index.html`）にページ固有 `<style>` タグが存在し、`workbook/cheatsheet_accounts_formulas.html` 等に多数のインライン `style="..."` 属性が存在するが、新規スタイル追加時は原則として `assets/css/textbook.css` にクラスとして集約する。
- `workbook/*.html` の `.part-pill` 表記（`"Part 6：..."`）と `index.html` / `curriculum-master.json`（`"Workbook：..."`）の呼称差、および `study-helper.js` が `[data-mark-complete]` 未完了ラベルを一律 `"この章を学習完了にする"` で上書きする挙動は既知の外れ値（詳細は [docs/DECISIONS.md](docs/DECISIONS.md) の負債バックログ参照）。
