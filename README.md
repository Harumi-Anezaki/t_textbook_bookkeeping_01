[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

# Nissho Bookkeeping Level 2 Complete Self-Study Textbook & Workbook

An offline-ready HTML learning portal and mixed A4 portrait/landscape PDF build system designed in Japanese to guide complete beginners (without Level 3 certification) to pass the Nissho Bookkeeping Level 2 exam (both CBT and paper formats).

## Features

- **Step-by-Step Curriculum (25 Chapters + 4 Workbooks)**: Covers Study Guide (Part 0), Level 3 Foundations (Part 1: 6 chapters), Level 2 Commercial Bookkeeping (Parts 2–3: 10 chapters), and Level 2 Industrial Bookkeeping (Parts 4–5: 8 chapters), plus a 100-Question Journal Drill, Account Dictionary & Formula Cheatsheet, and 2 Full-Length Mock Exams (Workbook: 4 volumes).
- **5-Element Color & Monochrome-Safe Design**: Every account title carries an explicit 5-element badge (`[資]` Asset, `[負]` Liability, `[純]` Equity, `[収]` Revenue, `[費]` Expense) so learners can distinguish elements clearly on both color screens and black-and-white printouts.
- **Rich SVG Diagrams & 12 Standardized Accounting Components**: Built-in support for journal cards, T-accounts, 8-column worksheets, financial statements (B/S, P/L, Cost Report, Statement of Changes in Equity), consolidated worksheets, process-costing 2×2 boxes, industrial account flowcharts, Schlatter variance diagrams, timelines, and CVP break-even charts.
- **Interactive Browser Study Helpers**: Includes individual and expand-all answer toggles for exercises, alongside a `localStorage`-backed progress tracker displaying overall and per-part completion percentages.
- **Mixed A4 Portrait/Landscape PDF Build & Automated Verification Pipeline**: Uses Headless Chrome/Edge and PyMuPDF to generate per-unit PDFs and a single merged book PDF with hierarchical TOC bookmarks and unified page footers (automatically switching wide worksheets to A4 landscape), backed by Python verification scripts for debit/credit balance and print layout bounds.

## Requirements

- **For Browsing & Studying the HTML Edition Only**
  - Any modern web browser (Google Chrome, Microsoft Edge, Firefox, Safari, etc.)
  - No internet connection or local web server required (`index.html` can be opened directly via `file://`)
- **For Building PDFs & Running Automated Verification Scripts**
  - Python 3.10 or higher
  - Python packages: `pymupdf`, `beautifulsoup4`
  - Google Chrome or Microsoft Edge (used for headless PDF rendering)

## Installation & Usage

### 1. Start Studying in Your Browser

Open `index.html` directly in your web browser. From the portal page, navigate to any chapter or workbook, toggle exercise answers, and track your completion progress.

### 2. Build Individual & Merged Textbook PDFs

Install the required Python packages and run `scripts/build_pdfs.py` to generate 30 individual PDFs under `pdf/individual/` and the complete merged book PDF (`pdf/日商簿記2級_完全独学テキスト_合本版.pdf`).

```powershell
pip install pymupdf beautifulsoup4

# Self-test the PDF build pipeline in a temporary directory using the component showcase
python scripts/build_pdfs.py --test-showcase

# Build all individual PDFs and the merged complete textbook PDF
python scripts/build_pdfs.py
```

### 3. Run Automated Accounting, HTML & Print Layout Verifications

After editing textbook content or styles, run the verification scripts below to ensure debit/credit balance, zero legacy syllabus terms, valid local links, and overflow-free A4 print rendering.

```powershell
# Verify journal entry balance, closed T-account totals, syllabus compliance, and mock exam weights
python scripts/verify_accounting.py

# Fast HTML structure and relative link check (skips Headless Chrome rendering)
python scripts/verify_html_print.py --skip-chrome

# Full verification including Headless Chrome A4 portrait/landscape dimensions, overflow, and page breaks
python scripts/verify_html_print.py
```

## Configuration

- **API Keys & Environment Variables**: None required. This project makes zero external API calls and needs no `.env` file.
- **Browser Storage (`localStorage`)**: Completion checkmarks are stored locally under the browser `localStorage` key `boki2_textbook_progress_v1` and are never transmitted externally (you can clear them anytime via the reset button on the portal page).
- **PDF Build CLI Options**: `scripts/build_pdfs.py` accepts `--workers <count>` (default `4`), `--out-dir <path>`, and `--allow-partial` (builds available files without requiring all units).

## Project Structure & Documentation

- `AGENTS.md`: Repository map, guardrails, and coding/authoring conventions
- `docs/SPEC.md`: Factual specification of implemented features, content structure, and pipeline scripts
- `docs/DECISIONS.md`: Architectural decisions, excluded topics (Non-Goals), and technical debt backlog
- `docs/VERIFY.md`: Smoke test checklist and automated verification commands
- `specs/design-system-spec.md` / `specs/curriculum-master.json`: Authoring design system specification and curriculum/account master data

## Notes & Limitations

- The `pdf/` directory is treated as a build artifact and excluded from Git tracking via `.gitignore`. After freshly cloning the repository, run `python scripts/build_pdfs.py` to generate the PDF files linked from `index.html`.
- When printing directly from a web browser (`Ctrl+P`), enable "Background graphics" in the print dialog so 5-element colors and diagrams render crisply; all hidden answer blocks expand automatically in print mode.
- Content strictly follows the current Japanese Nissho Bookkeeping Level 2 & 3 exam syllabus (including revenue recognition, tax effect accounting, leases, and consolidation) and intentionally excludes abolished legacy topics.
- Study progress is saved per browser profile in `localStorage` and does not automatically sync across different devices or browsers.
