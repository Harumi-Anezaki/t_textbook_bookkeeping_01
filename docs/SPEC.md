# 仕様書（SPEC.md）

本書は既存ソースコードおよび `specs/` から抽出した、現在実装済みの機能・コンテンツ・ビルド／検証パイプラインの事実ベース仕様です。コンポーネントHTML構造や執筆細則の正本は [specs/design-system-spec.md](../specs/design-system-spec.md) および [specs/curriculum-master.json](../specs/curriculum-master.json) を参照してください。

---

## 1. プロダクト概要
- **タイトル**：ゼロから合格！高校生のための日商簿記2級 完全独学テキスト＆問題集
- **対象学習者**：簿記知識ゼロ（3級未取得）から日商簿記2級（CBT試験・統一筆記試験の両対応）合格を目指す独学者・高校生
- **提供形態**：
  1. **HTML版（ブラウザ学習）**：オフラインで開ける学習ポータル＋単元別HTML（解答開閉トグル・学習進捗保存機能付き）
  2. **PDF版（印刷・タブレット学習）**：単元別PDF（30ファイル）および統一ページ番号・階層しおり（TOC）付き完全合本PDF（1ファイル）

---

## 2. コンテンツ構成（全29単元 ＋ ポータル ＋ ショーケース）

[specs/curriculum-master.json](../specs/curriculum-master.json) に定義された7パート・全29単元で構成される。

| パートID | パート名 | 収録ファイル | 単元数 |
| --- | --- | --- | ---: |
| — | 公式学習ポータル（目次・進捗管理） | `index.html` | 1 |
| `part0` | Part 0：学習ガイド・合格ロードマップ | `chapters/00_guide.html` | 1 |
| `part1` | Part 1：簿記3級基礎（ゼロからの土台固め） | `chapters/01_boki_basics.html` 〜 `06_worksheet_fs_3kyu.html` | 6 |
| `part2` | Part 2：2級商業簿記①（期中取引・資産負債・純資産） | `chapters/07_com_cash_bank.html` 〜 `12_com_fx_equity_tax.html` | 6 |
| `part3` | Part 3：2級商業簿記②（決算・本支店・税効果・連結） | `chapters/13_com_branch_mfg.html` 〜 `16_com_consolidation.html` | 4 |
| `part4` | Part 4：2級工業簿記①（原価の流れ・費目別・個別/単純総合） | `chapters/17_ind_overview_flow.html` 〜 `20_ind_job_simple_process.html` | 4 |
| `part5` | Part 5：2級工業簿記②（応用総合・標準・直接/CVP・本社工場） | `chapters/21_ind_process_advanced.html` 〜 `24_ind_hq_factory_fs.html` | 4 |
| `workbook` | Workbook：直前ドリル・チートシート・模擬試験 | `workbook/drill_journal_100.html`（仕訳100本ノック）<br>`workbook/cheatsheet_accounts_formulas.html`（勘定科目辞書＆公式チートシート）<br>`workbook/mock_exam_01.html`（第1回模試）<br>`workbook/mock_exam_02.html`（第2回模試） | 4 |
| — | デザインシステム実装見本 | `specs/component-showcase.html` | 1 |

---

## 3. 画面・インタラクティブ機能仕様（`assets/js/study-helper.js`）

### 3.1 学習進捗トラッカー
- **目次ポータル（`index.html`）**：
  - 全29単元のチェックボックス（`input[type="checkbox"][data-chapter-id][data-part]`）の状態を集計し、全体完了数（`#progress-count`：`X / 29`）、達成率（`#progress-percent`：`XX%`）、プログレスバー幅（`#progress-bar-fill`）、およびパート別完了数（`[data-part-counter]`）をリアルタイム更新する。
  - 「進捗をリセット」ボタン（`#reset-progress`）クリックで保存データを空オブジェクト `{}` に初期化し、全チェックを解除する。
- **各単元ページ（`chapters/*.html`, `workbook/*.html`）**：
  - 上部ナビゲーション内の完了トグルボタン（`[data-mark-complete="<id>"]`）で当該単元の完了／未完了を切り替え、`aria-pressed` 属性とボタンラベルを更新する。
- **永続化ストレージ**：
  - 保存先：`window.localStorage`
  - キー名：`boki2_textbook_progress_v1`
  - データ形式：JSONオブジェクト（例：`{"00_guide": true, "01_boki_basics": true}`）
  - プライベートブラウジング等で `localStorage` が利用不可の場合も例外を握りつぶし画面操作を継続する。

### 3.2 演習問題の解答・解説トグル
- 各解答ブロック内の `.answer-toggle` ボタンクリックにより、対応する `.answer-body` の `.is-open` クラスと `aria-expanded` 属性を切り替える（開：「解答を隠す」／閉：「解答・解説を表示」、`data-label-open` / `data-label-close` 属性によるカスタム文言にも対応）。
- `.toggle-all-answers`（または `#toggle-all-answers`）ボタンにより、ページ内の全解答を一括展開／一括収納できる（1件でも閉じていれば全展開、すべて開いていれば全収納）。

---

## 4. デザインシステム＆印刷レイアウト仕様（`assets/css/`）

- **5要素カラー＆モノクロ対応バッジ**：
  - 資産 `[資]`（青 `#1D4ED8`）、負債 `[負]`（赤 `#DC2626`）、純資産 `[純]`（紫 `#7C3AED`）、収益 `[収]`（緑 `#15803D`）、費用 `[費]`（橙 `#D97706`）。
- **全12標準コンポーネント**：
  1. `.journal-entry`（仕訳カード）
  2. `.t-account`（T勘定）
  3. `.worksheet-8col`（8桁精算表 — A4横）
  4. `.fs-bs` / `.fs-pl` / `.fs-cr`（貸借対照表・損益計算書・製造原価報告書）
  5. `.fs-ss`（株主資本等変動計算書 — A4横）
  6. `.consolidation-ws`（連結精算表 — A4横）
  7. `.ledger-table`（商品有高帳・部門費配賦表・原価計算表）
  8. `.cost-box`（総合原価計算 2×2ボックス図）
  9. `.flow-svg`（工業簿記 勘定連絡図 SVG）
  10. `.variance-svg`（シュラッター図・原価差異分析図 SVG）
  11. `.timeline-svg`（経過勘定・端数利息・償却原価・連結タイムテーブル SVG）
  12. `.cvp-svg`（CVP損益分岐点グラフ SVG）
- **印刷時（`@media print`）の自動挙動**：
  - 基本ページサイズは **A4縦**（余白 上16mm・左右14mm・下18mm、印刷幅182mm）。
  - `<section class="landscape-section">` 区間のみ `@page landscape-page` により自動で **A4横**（余白 上左右14mm・下16mm、印刷幅269mm）へ切り替わる。
  - ナビゲーション等の `.screen-only` 要素は非表示となり、閉じている `.answer-body` はすべて自動展開される。

---

## 5. PDFビルド＆自動検証スクリプト仕様（`scripts/`）

外部Pythonパッケージとして `pymupdf` および `beautifulsoup4`、ローカルブラウザとして Google Chrome または Microsoft Edge を使用する。

| スクリプト | 役割・検証内容 | 主なCLIオプション |
| --- | --- | --- |
| `scripts/build_pdfs.py` | `index.html` と全29単元を並列 Headless Chrome/Edge で `pdf/individual/*.pdf`（計30本）へ出力し、全29単元をパート/章の2階層TOC（しおり）と統一通しページ番号（`X / 総ページ数 ページ`）付きで `pdf/日商簿記2級_完全独学テキスト_合本版.pdf` に結合・検証する。（※`pdf/` はビルド生成物として `.gitignore` 対象） | `--root`, `--out-dir`, `--workers <N>`（既定4）, `--allow-partial`, `--test-showcase` |
| `scripts/verify_accounting.py` | 全29単元の (1) `.journal-entry` 貸借合計一致・4セル構造・プレースホルダ不在、(2) `tr.t-total` 付き `.t-account` の左右合計一致、(3) 廃止論点7語の本文混入ゼロ、(4) `mock_exam_01`/`02` の配点合計100点＆商簿60点/工簿40点配分 を検証する。 | `--root`, `--allow-partial`, `--target <files...>`, `--json` |
| `scripts/verify_html_print.py` | `index.html` と全29単元の (1) DOCTYPE/UTF-8/title等のHTML基本構造、(2) ローカル相対リンク切れ不在、(3) 章必須セクションとワイド帳表の `.landscape-section` 包み、(4) Headless Chrome 仮出力PDFのA4縦横寸法・テキスト/図形の左右20pt境界はみ出し不在・演習と解答のページ分離・PDF内解答テキスト可視性 を検証する。 | `--root`, `--allow-partial`, `--target <files...>`, `--skip-chrome` |
