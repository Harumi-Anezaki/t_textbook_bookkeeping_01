# 設計判断ログ・Non-Goals・技術負債バックログ（DECISIONS.md）

---

## 1. 確定済みの設計判断（Architectural Decisions）

### ADR-001：フレームワーク・外部CDN不使用の完全オフライン静的構成
- **決定**：フロントエンドはビルドツール（Node.js / Vite 等）や外部CDN（Webフォント・CSSフレームワーク等）を使わず、相対パス参照のみの HTML5 + CSS3 + ES5 Vanilla JS で構成する。
- **理由**：ローカルで `index.html` を直接ダブルクリック（`file://`）しても、Headless Chrome でPDF変換しても、ネットワーク環境に左右されず常に同一レイアウトで高速・確実に描画できるようにするため。

### ADR-002：単一HTMLソースからの「ブラウザ対話学習 × A4縦横混在PDF」デュアル出力
- **決定**：学習用Webページと印刷用原稿を別々に管理せず、CSS `@media print` と名前付きページ `@page landscape-page`（`.landscape-section`）を用いて同一HTMLから Headless Chrome + PyMuPDF で単元別PDFおよび通しページ番号・TOC付き合本PDFを生成する。
- **理由**：Web版とPDF版の内容乖離（数値修正漏れ等）を根本的に防ぎつつ、8桁精算表・株主資本等変動計算書・連結精算表のような超ワイド帳表を文字潰れなくA4横に収めるため。

### ADR-003：会計ルール・出題区分・組版崩れのPython自動検証ゲート
- **決定**：`scripts/verify_accounting.py` と `scripts/verify_html_print.py` により、全仕訳カードの貸借一致、T勘定の締切合計、廃止論点ワードの混入防止、模試配点（60点＋40点＝100点）、およびPDFレンダリング後の横幅オーバーフロー・改ページ分離を機械的に検査する。
- **理由**：簿記教材において致命的となる計算ミス・貸借不一致・旧試験範囲の混入・印刷時の表切れを人手レビューのみに頼らず防止するため。

### ADR-004：`pdf/` ディレクトリのビルド生成物扱い（`.gitignore` 除外）
- **決定**：`pdf/` 配下（合本PDFおよび `pdf/individual/*.pdf`）は `.gitignore` に登録し、Gitのバージョン管理対象から除外する。
- **理由**：バイナリPDF群（約20MB規模）をコミットごとに追跡するとリポジトリが肥大化し差分競合の原因となるため。PDF一式は `python scripts/build_pdfs.py` によりHTMLソースから決定論的に再生成できる。

---

## 2. 現行仕様で明確に除外している範囲（確定済み除外事項）

### 旧出題区分（廃止論点）の完全除外
`specs/design-system-spec.md` および `specs/curriculum-master.json` に基づき、現行の日商簿記2級・3級出題範囲から外れた以下の論点は意図的に一切収録しない（`verify_accounting.py` で混入を自動ブロック）：
- 特殊商品売買（割賦販売・試用販売・委託販売・未着品売買）
- 3伝票制・5伝票制
- 大陸式決算法（英米式のみ採用）
- 偶発債務の対照勘定法・評価勘定法（保証債務のみ現行範囲として収録）

---

## 3. 意図的に実装しない機能（Non-Goals）および保留オプション

### 3.1 確定済みの Non-Goals（実装しない方針）
- **ダークモード切替機能**：印刷紙面（A4縦・横PDF）と統一されたライト配色および5要素カラーバッジの視認性を維持するため、ダークモードは実装しない。
- **日商簿記1級または他資格への拡張**：本リポジトリは「日商簿記2級（ゼロから学ぶための3級基礎ブリッジを含む）」専用教材リポジトリとして維持し、日商簿記1級や他資格のコンテンツは混在させない。

### 3.2 保留・将来検討オプション（現時点では未実装・明示的な指示があるまで追加しない）
- **CBT本番画面を模した仕訳入力・自動採点フォーム機能**：現状は電卓＋紙／頭で解いて解答トグルで答え合わせする設計で完結している。絶対禁止（Non-Goal）とはしないが、明示的な要件追加の指示がない限り実装しない。
- **ユーザーアカウント登録・クラウド間の学習進捗同期（サーバーDB連携）**：現状はブラウザ `localStorage` のみのオフライン設計で完結している。絶対禁止（Non-Goal）とはしないが、明示的な要件追加の指示がない限り実装しない。

---

## 4. 技術的負債・衛生改善バックログ（Phase 4 棚卸し・未着手）

> **運用ルール**：以下の項目は機能追加やドキュメント移行と同時に変更せず、解消する場合は別セッションにて `cleanup_and_split` スキルを実行し、検証スクリプト（[docs/VERIFY.md](VERIFY.md)）を通しながら段階的に実施すること。

| 優先度 | 対象箇所 | 現状の課題・外れ値内容 | 推奨アクション |
| :---: | --- | --- | --- |
| **中** | ルート（Python依存定義） | `scripts/*.py` が `pymupdf` と `beautifulsoup4` に依存しているが、`requirements.txt` 等が存在しない。 | `requirements.txt` を追加し、セットアップ再現性を高める。 |
| **中** | `assets/js/study-helper.js`（174〜182行付近） / `workbook/*.html` | `workbook/*.html` の完了ボタン初期テキストは「この別冊を学習完了にする」「第1回模試を完了にする」等だが、JS初期化時に一律 `"この章を学習完了にする"` で上書きされる。 | HTML側の初期テキストまたは `data-label-*` 属性を保持して未完了ラベルに使うよう改善する。 |
| **低** | `chapters/06_worksheet_fs_3kyu.html`, `workbook/*.html`, `index.html` | 本編で唯一 `06_worksheet_fs_3kyu.html` に `<style>` タグがあり、`mock_exam_01.html` と `mock_exam_02.html` では同一の模試用 `<style>` が重複定義されている。また `workbook/cheatsheet_accounts_formulas.html` にインライン `style` 属性が308箇所ある。 | 重複・汎用スタイルを `assets/css/textbook.css`（または別冊用サブCSS）へ段階的に集約する。あわせて `textbook.css`（1,356行）の論理分割要否を検討する。 |
| **低** | `scripts/verify_accounting.py`（28行目） | 正規表現定数 `POINTS_ATTR_RE` が定義されているがどこからも参照されていない。 | 不要であれば削除する。 |
| **低** | `assets/css/textbook.css` | `.page-container`, `.amount`, `.tabular-num`, `.double-rule`, `.subtotal-rule`, `.el-badge`, `.el-asset`, `.el-liability`, `.el-equity`, `.el-revenue`, `.el-expense` の計11クラスが全HTML/JSで未参照。 | デザインシステムの将来予約エイリアスとして残すか整理するか判断する。 |
| **低** | `workbook/*.html` の `.part-pill` | `index.html` / `curriculum-master.json` では `"Workbook：..."` 表記だが、`workbook/*.html` 内のバッジでは `"Part 6：実践・直前対策編（...）"` と表記されている。 | 意図的な併記か表記統一対象かを確認の上、必要に応じて揃える。 |
