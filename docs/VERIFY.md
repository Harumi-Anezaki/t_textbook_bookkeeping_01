# 検証・スモークテスト手順（VERIFY.md）

教材HTML・CSS・JS・Pythonスクリプト・ドキュメントを変更した際は、完了前に以下の手順で既存機能と組版・会計整合性が壊れていないことを確認してください。

---

## 1. シークレット混入検査（必須）
リポジトリ内にハードコードされたAPIキー・トークン等が存在しないことを確認します。

```powershell
python "$HOME/.gemini/config/scripts/check_secrets.py" --all
```
- **合格基準**：`No hardcoded secrets detected.` と出力され、終了コードが `0` であること。

---

## 2. 会計整合性・出題範囲の自動検証（教材HTML変更時は必須）
全29単元の仕訳貸借一致、締切済T勘定の合計一致、廃止論点ワード混入ゼロ、模擬試験の配点整合性（100点満点：商簿60点／工簿40点）を検証します。

```powershell
# 全単元を一括検証
python scripts/verify_accounting.py

# 特定の章・別冊のみを高速検証する場合
python scripts/verify_accounting.py --target chapters/10_com_securities.html
```
- **合格基準**：`Errors` が0件で `Result: PASS`（終了コード `0`）となること。

---

## 3. HTML構造・リンク切れ・PDF印刷レイアウトの自動検証（HTML/CSS変更時は必須）
DOCTYPE・文字コード（UTF-8）・相対リンク切れ・`.landscape-section` 包み構造・Headless Chrome によるA4縦横寸法・左右はみ出し・演習/解答の改ページ分離および印刷時の解答展開を検証します。

```powershell
# 高速チェック（HTML構造・ローカルリンク検証のみ、Chrome描画スキップ）
python scripts/verify_html_print.py --skip-chrome

# フルチェック（Headless Chrome / Edge による全30ファイルのPDF組版検証を含む）
python scripts/verify_html_print.py

# 特定ファイルのみPDF組版検証を行う場合
python scripts/verify_html_print.py --target chapters/06_worksheet_fs_3kyu.html
```
- **合格基準**：`Result: PASS`（終了コード `0`）となること。

---

## 4. PDFビルドパイプラインの確認（PDF出力・CSS・`build_pdfs.py` 変更時）

```powershell
# 一時ディレクトリでのショーケース単体ビルド自己テスト（pdf/ を書き換えない安全な検証）
python scripts/build_pdfs.py --test-showcase

# 全単元PDF（pdf/individual/*.pdf）と合本PDF（pdf/日商簿記2級_完全独学テキスト_合本版.pdf）の本番生成
python scripts/build_pdfs.py
```
- **合格基準**：`Result: PASS` と出力され、しおり（TOC）件数・総ページ数の検証エラーが発生しないこと。
- ※ `pdf/` は `.gitignore` で除外されたビルド生成物のため、`index.html` 上のPDFリンクから実ファイルを開く確認を行う場合は事前に `python scripts/build_pdfs.py` を実行しておくこと。

---

## 5. ブラウザ手動スモークテスト（UI・JS変更時）
1. `index.html` をブラウザで開く。
2. 任意の章のチェックボックスをON/OFFし、上部の進捗カウンタ（`X / 29`・`XX%`・プログレスバー）とパート別カウンタが連動すること、ページ再読み込み後も状態が保持されることを確認する。
3. 任意の章（例：`chapters/10_com_securities.html`）へ遷移し、以下を確認する：
   - 上部ナビの完了ボタンクリックで完了状態が切り替わり、`index.html` に戻るとチェック状態が同期していること。
   - 末尾の解答セクションで個別の「解答・解説を表示」ボタンおよび「すべての解答を表示」ボタンが正常に開閉すること。
   - ブラウザ印刷プレビュー（`Ctrl+P`）を開いた際、上部ナビが非表示になり、閉じていた解答がすべて展開表示されること（ワイド帳表を含む `chapters/06_worksheet_fs_3kyu.html` 等では当該ページのみA4横に切り替わること）。
