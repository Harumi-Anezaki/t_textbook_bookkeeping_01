# 日商簿記2級 独学テキスト デザインシステム＆執筆仕様書 (`design-system-spec.md`)

本書は、**簿記知識ゼロの高校生（簿記3級未取得）** が **日商簿記2級（CBT・統一筆記の両対応）** に独学で合格するための HTML/PDF テキストシリーズの統一仕様書です。  
執筆者（Author）は必ず本仕様書および `specs/curriculum-master.json` の勘定科目リスト・ファイル構成に従って各章・問題集を作成してください。

---

## 1. 絶対遵守ルール（執筆前チェック）

1. **仕訳の貸借一致（必須）**
   - すべての `.journal-entry` において、**借方金額合計 ＝ 貸方金額合計** を必ず成立させること。
   - 金額はすべて半角数字＋3桁カンマ区切り（例：`120,000`）で記述し、`.yen` クラスを付与すること。
   - **重要**：抽象的なパターン説明や未確定数値（`xxx` や `○○円` や貸借不一致の数値）に `.journal-entry` クラスを**絶対に使わない**こと。パターン説明は本文の箇条書きや `.callout-rule` 内でテキスト表記すること。
2. **現行の日商簿記2級・3級出題区分のみを扱う（旧範囲の除外）**
   - **必ず含める現行範囲**：収益認識会計基準（契約資産・契約負債・返金負債・変動対価）、リース会計、税効果会計、連結会計（資本連結・成果連結・未実現利益・連結精算表）、圧縮記帳、外貨建取引・為替予約（振当処理）、株主資本等変動計算書、本支店会計、製造業会計、個別/総合/標準/直接原価計算、CVP分析、本社工場会計、消費税（税抜方式）、電子記録債権・債務、クレジット売掛金。
   - **絶対に含めない廃止論点**：割賦販売・試用販売・委託販売・未着品などの特殊商品売買、3伝票制・5伝票制、大陸式決算法（英米式のみ採用）、偶発債務の対照勘定法・評価勘定法（保証債務のみ現行範囲）。
3. **5要素カラー＆モノクロ対応テキストバッジ**
   - すべての勘定科目には原則として以下の5要素バッジを付与し、白黒印刷でも識別可能にする。
     - 資産 `<span class="badge badge-asset">[資]</span>`（文字 `#1D4ED8` / 背景 `#EFF6FF`）
     - 負債 `<span class="badge badge-liability">[負]</span>`（文字 `#DC2626` / 背景 `#FEF2F2`）
     - 純資産 `<span class="badge badge-equity">[純]</span>`（文字 `#7C3AED` / 背景 `#F5F3FF`）
     - 収益 `<span class="badge badge-revenue">[収]</span>`（文字 `#15803D` / 背景 `#F0FDF4`）
     - 費用 `<span class="badge badge-expense">[費]</span>`（文字 `#D97706` / 背景 `#FFFBEB`）
   - ※ `貸倒引当金`・`減価償却累計額` などの評価勘定は `[資]` バッジを付与し、控除表示時は `.contra-amount` と `△` を併用する。
4. **リンクとアセット読み込み**
   - `chapters/*.html` および `workbook/*.html` からは、必ず以下の相対パスでCSS/JSを読み込む：
     ```html
     <link rel="stylesheet" href="../assets/css/textbook.css">
     <link rel="stylesheet" href="../assets/css/print-landscape.css">
     ...
     <script src="../assets/js/study-helper.js"></script>
     ```
5. **印刷・改ページルール**
   - `h1, h2, h3`：`break-after: avoid`
   - `.journal-entry, .t-account, .cost-box, .svg-diagram, .example-card, .callout-box, .summary-card`：`break-inside: avoid`
   - `.exercises-section` と `.answers-section`：`break-before: page`（演習問題と解答解説が同じページに混在しないようにする）
   - 超ワイド帳表（`.worksheet-8col`, `.fs-ss`, `.consolidation-ws`）は必ず `<section class="landscape-section">...</section>` で囲み、A4横（269mm幅）で出力する。
   - すべての `<div class="answer-body">` はスクリーン上では `.answer-toggle` ボタンで開閉できるが、PDF印刷時は `@media print` により**全件自動展開**される。

---

## 2. 標準章テンプレート（Chapter Skeleton）

すべての章（`chapters/00_guide.html` 〜 `chapters/24_ind_hq_factory_fs.html`）は以下の順序・構造で作成する。

```html
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>第X章 章タイトル | 日商簿記2級 独学テキスト</title>
  <link rel="stylesheet" href="../assets/css/textbook.css">
  <link rel="stylesheet" href="../assets/css/print-landscape.css">
</head>
<body>
  <main class="chapter-container">
    <!-- スクリーン専用ナビゲーション（印刷時非表示） -->
    <nav class="chapter-nav screen-only">
      <a href="前章.html">← 前の章</a>
      <a href="../index.html">目次ポータル</a>
      <button type="button" class="answer-toggle" data-mark-complete="XX_chapter_id">この章を学習完了にする</button>
      <a href="次章.html">次の章 →</a>
    </nav>

    <!-- 1. 章カバーヘッダー -->
    <header class="chapter-header">
      <div class="chapter-meta-row">
        <span class="part-pill">Part X：パート名</span>
        <span class="bridge-badge">3級→2級 ブリッジ解説</span>
        <span class="study-time">目安学習時間：XX分</span>
        <span class="cbt-tag">CBT第X問 頻出</span>
      </div>
      <h1>第X章：章タイトル</h1>
      <div class="objectives-box">
        <div class="objectives-box-title">この章で身につけること（到達目標）</div>
        <ul>
          <li>到達目標1</li>
          <li>到達目標2</li>
        </ul>
      </div>
    </header>

    <!-- 2. 身近な高校生ストーリー導入 -->
    <section class="story-intro">
      <div class="story-intro-title">身近な高校生ストーリー：テーマ名</div>
      <p>高校生活（部活・バイト・文化祭・クラス企画など）を例にした導入ストーリー。</p>
    </section>

    <!-- 3. 本文セクション（図解 → 表/仕訳 → 3ステップ例題 の順で展開） -->
    <h2>1. セクション見出し</h2>
    <p>わかりやすい導入解説。</p>
    <!-- .svg-diagram / .cost-box / .ledger-table / .journal-entry / .t-account -->
    <!-- .example-card (3ステップ解法) -->

    <!-- 4. ひっかけ注意・試験のワナ / CBT対策コラム -->
    <div class="callout-box callout-trap">
      <div class="callout-title">ひっかけ注意！試験のワナ</div>
      受験生が陥りやすいミスと回避法。
    </div>

    <!-- 5. 1ページまとめカード -->
    <section class="summary-card">
      <div class="summary-card-title">第X章 1ページまとめカード</div>
      <ul>
        <li>要点1</li>
        <li>要点2</li>
      </ul>
    </section>

    <!-- 6. 演習問題セクション（必ず改ページ） -->
    <section class="exercises-section">
      <h2>第X章 確認演習問題</h2>
      <div class="exercise-item">
        <div class="exercise-title">問題1：タイトル</div>
        <p>問題文</p>
      </div>
    </section>

    <!-- 7. 解答・解説セクション（必ず改ページ・PDF印刷時は自動展開） -->
    <section class="answers-section">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <h2>第X章 解答・解説</h2>
        <button type="button" class="answer-toggle toggle-all-answers screen-only">すべての解答を表示</button>
      </div>
      <div class="answer-item">
        <div class="answer-title">解答1：タイトル</div>
        <button type="button" class="answer-toggle" aria-expanded="false">解答・解説を表示</button>
        <div class="answer-body">
          <!-- 解答の解説や .journal-entry -->
        </div>
      </div>
    </section>
  </main>
  <script src="../assets/js/study-helper.js"></script>
</body>
</html>
```

---

## 3. 全12標準コンポーネント HTMLテンプレート

### (1) `.journal-entry`（仕訳カード）
- **用途**：取引仕訳・決算整理仕訳・複合仕訳の提示。
- **ルール**：`col.col-acct` (34%), `col.col-amt` (16%) を使用し、金額セルは `class="yen"`。借方合計＝貸方合計を厳守。

```html
<div class="journal-entry">
  <div class="je-header">例題：取引タイトル</div>
  <table>
    <colgroup>
      <col class="col-acct"><col class="col-amt"><col class="col-acct"><col class="col-amt">
    </colgroup>
    <thead>
      <tr><th>借方科目</th><th>借方金額（円）</th><th>貸方科目</th><th>貸方金額（円）</th></tr>
    </thead>
    <tbody>
      <tr>
        <td>仕入 <span class="badge badge-expense">[費]</span></td>
        <td class="yen">120,000</td>
        <td>買掛金 <span class="badge badge-liability">[負]</span></td>
        <td class="yen">120,000</td>
      </tr>
    </tbody>
  </table>
  <div class="je-footer"><strong>思考ステップ：</strong> 解説文</div>
</div>
```

### (2) `.t-account`（T勘定）
- **用途**：総勘定元帳への転記・繰越処理・仕掛品勘定などの残高整理。複数並べる場合は `<div class="t-account-grid">` で2列配置可能。
- **スタイル**：中央の2px縦罫線、締切り二重線（`tr.t-total`）、`前期繰越`/`次期繰越` ハイライト（`.t-carryover`）。

```html
<div class="t-account">
  <div class="t-account-title">売掛金 <span class="badge badge-asset">[資]</span></div>
  <table>
    <colgroup>
      <col class="col-date"><col class="col-item"><col class="col-amt">
      <col class="col-date"><col class="col-item"><col class="col-amt">
    </colgroup>
    <thead>
      <tr><th>日付</th><th>相手科目</th><th>金額</th><th>日付</th><th>相手科目</th><th>金額</th></tr>
    </thead>
    <tbody>
      <tr>
        <td class="t-date">4/1</td><td class="t-carryover">前期繰越</td><td class="yen t-carryover">150,000</td>
        <td class="t-date">4/15</td><td>当座預金</td><td class="yen">150,000</td>
      </tr>
      <tr class="t-total">
        <td></td><td>合計</td><td class="yen">150,000</td>
        <td></td><td>合計</td><td class="yen">150,000</td>
      </tr>
    </tbody>
  </table>
</div>
```

### (3) `.worksheet-8col`（8桁精算表）
- **配置**：必ず `<section class="landscape-section">` の内側に配置（A4横 269mm幅）。セクション見出し（`<h2>`）も必ず `<section class="landscape-section">` の内側先頭に置くこと（外に出すと縦ページ末尾に孤立見出しが残るため）。
- **構造**：2段ヘッダー（試算表・修正記入・損益計算書・貸借対照表 × 借方/貸方）、`<span class="adj-ref">(1)</span>` 参照番号、`tr.ws-subtotal`、`tr.ws-income`、`tr.ws-total`。

```html
<section class="landscape-section">
  <div class="landscape-badge">A4横レイアウト</div>
  <div class="worksheet-8col">
    <table>
      <colgroup>
        <col class="col-acct">
        <col class="col-num"><col class="col-num"><col class="col-num"><col class="col-num">
        <col class="col-num"><col class="col-num"><col class="col-num"><col class="col-num">
      </colgroup>
      <thead>
        <tr>
          <th rowspan="2" class="col-group-sep">勘定科目</th>
          <th colspan="2" class="col-group-sep">試算表</th>
          <th colspan="2" class="col-group-sep">修正記入</th>
          <th colspan="2" class="col-group-sep">損益計算書</th>
          <th colspan="2">貸借対照表</th>
        </tr>
        <tr>
          <th>借方</th><th class="col-group-sep">貸方</th>
          <th>借方</th><th class="col-group-sep">貸方</th>
          <th>借方</th><th class="col-group-sep">貸方</th>
          <th>借方</th><th>貸方</th>
        </tr>
      </thead>
      <tbody>
        <!-- 行データ -->
      </tbody>
    </table>
  </div>
</section>
```

### (4) `.fs-bs`, `.fs-pl`, `.fs-cr`（財務諸表：B/S・P/L・製造原価報告書）
- 共通ラッパー `<div class="fs-card fs-bs fs-bs-account">`（勘定式B/S）、`<div class="fs-card fs-bs">`（報告式B/S）、`<div class="fs-card fs-pl">`（5段階利益P/L）、`<div class="fs-card fs-cr">`（製造原価報告書）。
- 控除項目（貸倒引当金・減価償却累計額・期末仕掛品等）は `<td class="yen contra-amount">△10,000</td>` を使用。
- 段階利益行は `tr.fs-profit-row`、最終合計行は `tr.fs-total-row`。

### (5) `.fs-ss`（株主資本等変動計算書）
- **配置**：必ず `<section class="landscape-section">` の内側に配置（セクション見出し `<h2>` も内側先頭に置くこと）。
- **構造**：`col.col-ss-item` + 11本の `col.col-ss-num` による多段入れ子ヘッダー（資本金・資本剰余金・利益剰余金・株主資本合計・評価換算差額等・純資産合計）。
- 行クラス：`tr.ss-balance`（期首・変動合計）、`tr.ss-end`（期末残高・二重線）。

### (6) `.consolidation-ws`（連結精算表）
- **配置**：必ず `<section class="landscape-section">` の内側に配置（セクション見出し `<h2>` も内側先頭に置くこと）。
- **列構成**：`col.col-cws-acct` (22%) ＋ `col.col-cws-num` (13%) × 6本（P社・S社・合算・修正消去借方・修正消去貸方・連結財務諸表）。
- セクション区切り：`tr.cws-section`、合計：`tr.cws-total`。

### (7) `.ledger-table`（商品有高帳・部門費配賦表・製造指図書別原価計算表）
- **商品有高帳**：`<div class="ledger-table ledger-stock">` に 11列構成（日付・摘要 ＋ 受入3・払出3・残高3＝9数値列）。A4縦（182mm）にそのまま収まる幅設計済み。
- **部門費配賦表 / 原価計算表**：`<div class="ledger-table">` 内に標準 `<table>` と `.yen`・`tr.ledger-total` を使用。

### (8) `.cost-box`（総合原価計算 2×2ボックス図）
- 2個並べる場合は `<div class="cost-box-grid">` を使用。
- セル装飾クラス：`.is-begin`（月初）、`.is-complete`（完成品）、`.is-spoilage`（仕損・減損）、`.is-end`（月末）。換算量は `<span class="cost-cell-eq">(125)</span>` で併記。

```html
<div class="cost-box">
  <div class="cost-box-title">加工費ボックス（平均法）</div>
  <div class="cost-box-body">
    <div class="cost-box-side cost-box-side-in">
      <div class="cost-box-cell is-begin">
        <div class="cost-cell-label">月初仕掛品（50%）</div>
        <div class="cost-cell-metrics"><span>200個 <span class="cost-cell-eq">(100)</span></span><span>22,000円</span></div>
      </div>
      <div class="cost-box-cell">
        <div class="cost-cell-label">当月投入</div>
        <div class="cost-cell-metrics"><span>800個 <span class="cost-cell-eq">(775)</span></span><span>188,000円</span></div>
      </div>
    </div>
    <div class="cost-box-side">
      <div class="cost-box-cell is-complete">
        <div class="cost-cell-label">完成品（100%）</div>
        <div class="cost-cell-metrics"><span>750個 <span class="cost-cell-eq">(750)</span></span><span>180,000円</span></div>
      </div>
      <div class="cost-box-cell is-end">
        <div class="cost-cell-label">月末仕掛品（50%）</div>
        <div class="cost-cell-metrics"><span>250個 <span class="cost-cell-eq">(125)</span></span><span>30,000円</span></div>
      </div>
    </div>
  </div>
  <div class="cost-box-footer">
    <div><span>換算計 (875)</span><span>210,000円</span></div>
    <div><span>換算計 (875)</span><span>210,000円</span></div>
  </div>
</div>
```

### (9) `.flow-svg`（工業簿記 勘定連絡図 SVG）
- `<div class="svg-diagram">` 内に `<svg class="flow-svg" viewBox="0 0 720 310">...</svg>` を配置。
- 材料[資]・賃金給料[費]・経費[費] → 直接費は仕掛品[資]、間接費は製造間接費[費]を経由して仕掛品[資] → 製品[資] → 売上原価[費] の流れを矢印で可視化。

### (10) `.variance-svg`（シュラッター図＆差異ボックス図 SVG）
- `<div class="svg-diagram">` 内に `<svg class="variance-svg" viewBox="0 0 720 300">...</svg>` を配置。
- 製造間接費の予算差異・能率差異・操業度差異を示すシュラッター図、および直接材料費・直接労務費の面積ボックス図を作成するときに使用。
- **SVG作成時の注意**：テキストの重なりを防ぐため、`viewBox` 内側に最低 20px の余白を取り、フォントサイズは `9.5`〜`13` の範囲で統一すること。

### (11) `.timeline-svg`（タイムテーブル図 SVG）
- `<div class="svg-diagram">` 内に `<svg class="timeline-svg" viewBox="0 0 720 175">...</svg>`（高さは内容に応じ調整）を配置。
- 経過勘定、手形割引の日数計算、満期保有目的債券の償却原価法、外貨為替予約、連結タイムテーブル（支配獲得日→X1→X2）に共通使用。

### (12) `.cvp-svg`（CVP損益分岐点グラフ SVG）
- `<div class="svg-diagram">` 内に `<svg class="cvp-svg" viewBox="0 0 680 310">...</svg>` を配置。
- 売上高線・総原価線・固定費線・損益分岐点（BEP）・安全余裕・利益/損失エリアを表示。

---

## 4. その他の補助コンポーネント

- **3ステップ解法カード**：`<div class="example-card">` ＋ `<ol class="step-list">`
- **注意・ワナ・アドバイス・CBTボックス**：
  - `.callout-box.callout-trap`（ひっかけ注意）
  - `.callout-box.callout-tip`（合格のコツ）
  - `.callout-box.callout-rule`（重要ルール）
  - `.callout-box.callout-cbt`（CBT試験操作・入力ポイント）
- **1ページまとめカード**：`<section class="summary-card">`

正確な実装サンプルは [component-showcase.html](component-showcase.html) を参照してください。
