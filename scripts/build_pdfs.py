#!/usr/bin/env python3
"""Generate individual PDFs via Headless Chrome and merge them with PyMuPDF TOC & page footers."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pymupdf

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

MERGED_FILENAME = "日商簿記2級_完全独学テキスト_合本版.pdf"


def configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def find_browser() -> Path:
    for candidate in CHROME_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Chrome or Edge executable not found.")


def render_single_pdf(
    browser: Path,
    html_path: Path,
    pdf_path: Path,
    profile_dir: Path,
) -> tuple[str, int]:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    profile_dir.mkdir(parents=True, exist_ok=True)
    file_uri = html_path.resolve().as_uri()
    cmd = [
        str(browser),
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-extensions",
        "--no-first-run",
        "--no-pdf-header-footer",
        f"--user-data-dir={profile_dir}",
        f"--print-to-pdf={pdf_path}",
        file_uri,
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )
    if proc.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(
            f"Failed to render {html_path.name} (rc={proc.returncode}): {proc.stderr.strip()}"
        )
    doc = pymupdf.open(str(pdf_path))
    try:
        pages = len(doc)
    finally:
        doc.close()
    if pages == 0:
        raise RuntimeError(f"Rendered PDF {pdf_path.name} has 0 pages")
    return html_path.name, pages


def find_cjk_fontfile() -> Path | None:
    candidates = [
        Path(r"C:\Windows\Fonts\BIZ-UDGothicR.ttc"),
        Path(r"C:\Windows\Fonts\meiryo.ttc"),
        Path(r"C:\Windows\Fonts\YuGothR.ttc"),
        Path(r"C:\Windows\Fonts\msgothic.ttc"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def add_unified_footers(doc: pymupdf.Document) -> None:
    total_pages = len(doc)
    fontfile = find_cjk_fontfile()
    fontname = "cjkfooter" if fontfile else "helv"

    for idx in range(total_pages):
        page = doc[idx]
        w = page.rect.width
        h = page.rect.height

        # Mask Chrome's per-chapter @bottom-center counter with a subtle white patch
        patch_rect = pymupdf.Rect(w / 2 - 55, h - 30, w / 2 + 55, h - 6)
        page.draw_rect(patch_rect, color=None, fill=(1, 1, 1))

        label = f"{idx + 1} / {total_pages} ページ" if fontfile else f"{idx + 1} / {total_pages}"
        fontsize = 8.5
        if fontfile:
            font = pymupdf.Font(fontfile=str(fontfile))
            text_w = font.text_length(label, fontsize=fontsize)
            x = (w - text_w) / 2
            y = h - 14
            page.insert_text(
                pymupdf.Point(x, y),
                label,
                fontsize=fontsize,
                fontname=fontname,
                fontfile=str(fontfile),
                color=(0.39, 0.45, 0.55),
            )
        else:
            text_w = pymupdf.get_text_length(label, fontname="helv", fontsize=fontsize)
            x = (w - text_w) / 2
            y = h - 14
            page.insert_text(
                pymupdf.Point(x, y),
                label,
                fontsize=fontsize,
                fontname="helv",
                color=(0.39, 0.45, 0.55),
            )


def merge_with_toc(
    entries: list[tuple[dict[str, Any], Path]],
    parts_map: dict[str, str],
    output_pdf: Path,
) -> tuple[int, int]:
    merged = pymupdf.open()
    toc: list[list[Any]] = []
    seen_parts: set[str] = set()
    current_page = 1

    try:
        for meta, pdf_path in entries:
            part_id = meta["part_id"]
            part_title = parts_map.get(part_id, part_id)
            if part_id not in seen_parts:
                seen_parts.add(part_id)
                toc.append([1, part_title, current_page])

            ch_num = meta.get("chapter_number")
            if part_id == "workbook":
                ch_title = meta["title"]
            else:
                ch_title = f"第{ch_num}章：{meta['title']}"
            toc.append([2, ch_title, current_page])

            src = pymupdf.open(str(pdf_path))
            try:
                src_pages = len(src)
                merged.insert_pdf(src)
            finally:
                src.close()
            current_page += src_pages

        add_unified_footers(merged)
        merged.set_toc(toc)
        try:
            merged.subset_fonts()
        except Exception:
            pass

        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        merged.save(str(output_pdf), garbage=4, deflate=True)
        total_pages = len(merged)
        toc_count = len(toc)
    finally:
        merged.close()

    # Verify saved output
    verify_doc = pymupdf.open(str(output_pdf))
    try:
        actual_pages = len(verify_doc)
        actual_toc = verify_doc.get_toc()
        if actual_pages != total_pages or actual_pages == 0:
            raise RuntimeError(f"Merged PDF page count verification failed: {actual_pages}")
        if len(actual_toc) != toc_count:
            raise RuntimeError(
                f"Merged PDF TOC count mismatch: expected {toc_count}, got {len(actual_toc)}"
            )
        for lvl, title, pg in actual_toc:
            if not (1 <= pg <= actual_pages):
                raise RuntimeError(f"Invalid TOC target page {pg} for {title!r}")
    finally:
        verify_doc.close()

    return total_pages, toc_count


def run_showcase_test(root: Path, browser: Path) -> int:
    showcase = root / "specs" / "component-showcase.html"
    if not showcase.exists():
        print(f"ERROR: showcase not found at {showcase}", file=sys.stderr)
        return 1

    tmp_dir = Path(tempfile.mkdtemp(prefix="boki_pdf_test_"))
    try:
        indiv_pdf = tmp_dir / "component-showcase.pdf"
        merged_pdf = tmp_dir / "showcase_merged_test.pdf"
        _, pages = render_single_pdf(browser, showcase, indiv_pdf, tmp_dir / "profile")

        test_entries = [
            (
                {
                    "id": "component_showcase",
                    "part_id": "part0",
                    "chapter_number": 0,
                    "title": "コンポーネント・ショーケース検証",
                },
                indiv_pdf,
            )
        ]
        parts_map = {"part0": "Design System Verification"}
        total_pages, toc_count = merge_with_toc(test_entries, parts_map, merged_pdf)
        size_kb = merged_pdf.stat().st_size / 1024
        print("=== PDF Build Pipeline Self-Test (component-showcase.html) ===")
        print(f"Individual PDF pages : {pages}")
        print(f"Merged test PDF pages: {total_pages}")
        print(f"TOC bookmarks        : {toc_count}")
        print(f"Merged PDF size      : {size_kb:.1f} KB")
        print("Result: PASS")
        return 0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Build individual and merged textbook PDFs.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Project root directory",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output pdf directory (defaults to <root>/pdf)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of parallel Chrome render workers",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Build only existing HTML files instead of requiring all 30",
    )
    parser.add_argument(
        "--test-showcase",
        action="store_true",
        help="Run pipeline self-test against specs/component-showcase.html in temp dir",
    )
    args = parser.parse_args()

    root: Path = args.root.resolve()
    browser = find_browser()

    if args.test_showcase:
        return run_showcase_test(root, browser)

    master_path = root / "specs" / "curriculum-master.json"
    if not master_path.exists():
        print(f"ERROR: curriculum-master.json not found at {master_path}", file=sys.stderr)
        return 1

    master: dict[str, Any] = json.loads(master_path.read_text(encoding="utf-8"))
    parts_map = {p["part_id"]: p["title"] for p in master.get("parts", [])}

    out_dir = (args.out_dir or (root / "pdf")).resolve()
    indiv_dir = out_dir / "individual"
    indiv_dir.mkdir(parents=True, exist_ok=True)

    render_jobs: list[tuple[Path, Path]] = []
    curriculum_entries: list[tuple[dict[str, Any], Path]] = []

    index_html = root / "index.html"
    if index_html.exists():
        render_jobs.append((index_html, indiv_dir / "index.pdf"))
    elif not args.allow_partial:
        print(f"ERROR: missing {index_html}", file=sys.stderr)
        return 1

    for meta in master.get("files", []):
        html_path = root / meta["path"]
        if not html_path.exists():
            if args.allow_partial:
                continue
            print(f"ERROR: missing curriculum file {html_path}", file=sys.stderr)
            return 1
        pdf_path = indiv_dir / f"{html_path.stem}.pdf"
        render_jobs.append((html_path, pdf_path))
        curriculum_entries.append((meta, pdf_path))

    if not curriculum_entries:
        print("ERROR: no curriculum HTML files found to merge.", file=sys.stderr)
        return 1

    tmp_profiles = Path(tempfile.mkdtemp(prefix="boki_chrome_profiles_"))
    try:
        results: dict[str, int] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futures = {}
            for idx, (html_path, pdf_path) in enumerate(render_jobs):
                prof = tmp_profiles / f"p_{idx}"
                fut = pool.submit(render_single_pdf, browser, html_path, pdf_path, prof)
                futures[fut] = html_path.name

            for fut in concurrent.futures.as_completed(futures):
                name, pages = fut.result()
                results[name] = pages
    finally:
        shutil.rmtree(tmp_profiles, ignore_errors=True)

    merged_pdf_path = out_dir / MERGED_FILENAME
    total_pages, toc_count = merge_with_toc(curriculum_entries, parts_map, merged_pdf_path)
    merged_mb = merged_pdf_path.stat().st_size / (1024 * 1024)

    print("=== PDF Build Summary ===")
    print(f"Individual PDFs built : {len(render_jobs)} -> {indiv_dir}")
    print(f"Merged book PDF       : {merged_pdf_path}")
    print(f"Merged total pages    : {total_pages}")
    print(f"Merged TOC bookmarks  : {toc_count}")
    print(f"Merged file size      : {merged_mb:.2f} MB")
    print("Result: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
