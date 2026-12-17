#!/usr/bin/env python3
"""Verify HTML structure, local links, chapter sections, and Headless Chrome PDF print layout."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pymupdf
from bs4 import BeautifulSoup

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

SKIP_LINK_PREFIXES = ("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "#")

# A4 dimensions in points (72 pt/in): 210mm x 297mm = 595.28 x 841.89 pt
A4_PORTRAIT_W = (580.0, 610.0)
A4_PORTRAIT_H = (825.0, 858.0)
A4_LANDSCAPE_W = (825.0, 858.0)
A4_LANDSCAPE_H = (580.0, 610.0)


def configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def find_browser() -> Path:
    for candidate in CHROME_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "Neither Chrome nor Edge executable found at expected Windows paths."
    )


def check_html_structure(html_text: str, soup: BeautifulSoup, rel_path: str) -> list[str]:
    errors: list[str] = []
    if not re.search(r"<!DOCTYPE\s+html\s*>", html_text, re.IGNORECASE):
        errors.append(f"[{rel_path}] Missing <!DOCTYPE html>")
    if soup.find("html") is None:
        errors.append(f"[{rel_path}] Missing <html> element")
    head = soup.find("head")
    if head is None:
        errors.append(f"[{rel_path}] Missing <head> element")
    else:
        title = head.find("title")
        if title is None or not title.get_text(strip=True):
            errors.append(f"[{rel_path}] Missing or empty <title>")
        charset_ok = False
        for meta in head.find_all("meta"):
            if str(meta.get("charset", "")).strip().lower() == "utf-8":
                charset_ok = True
                break
            content = str(meta.get("content", "")).lower()
            if "charset=utf-8" in content:
                charset_ok = True
                break
        if not charset_ok:
            errors.append(f"[{rel_path}] Missing UTF-8 <meta charset='UTF-8'>")
    if soup.find("body") is None:
        errors.append(f"[{rel_path}] Missing <body> element")
    return errors


def check_local_links(
    soup: BeautifulSoup,
    html_path: Path,
    root: Path,
    rel_path: str,
    curriculum_paths: set[Path],
    allow_partial: bool,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    pending: list[str] = []

    for tag in soup.find_all(["a", "link", "script", "img"]):
        attr = "href" if tag.name in {"a", "link"} else "src"
        raw_val = tag.get(attr)
        if not raw_val:
            continue
        val = str(raw_val).strip()
        if not val or val.startswith(SKIP_LINK_PREFIXES):
            continue

        clean_val = val.split("#", 1)[0].split("?", 1)[0].strip()
        if not clean_val:
            continue

        resolved = (html_path.parent / clean_val).resolve()
        if not resolved.exists():
            if allow_partial and resolved in curriculum_paths:
                pending.append(f"[{rel_path}] pending link target: {val}")
            else:
                errors.append(f"[{rel_path}] Broken local {attr}='{val}' (resolved: {resolved})")

    return errors, pending


def check_chapter_components(
    soup: BeautifulSoup,
    html_path: Path,
    rel_path: str,
    is_chapter: bool,
) -> list[str]:
    errors: list[str] = []

    if is_chapter:
        if soup.select_one(".exercises-section") is None:
            errors.append(f"[{rel_path}] Missing .exercises-section")
        if soup.select_one(".answers-section") is None:
            errors.append(f"[{rel_path}] Missing .answers-section")

    # Wide tables must always be wrapped inside .landscape-section
    for cls in (".worksheet-8col", ".fs-ss", ".consolidation-ws"):
        for el in soup.select(cls):
            if el.find_parent(class_="landscape-section") is None:
                errors.append(
                    f"[{rel_path}] {cls} must be wrapped inside <section class='landscape-section'>"
                )

    # Every .answer-item should contain .answer-body
    for idx, ans in enumerate(soup.select(".answer-item"), start=1):
        if ans.select_one(".answer-body") is None:
            errors.append(f"[{rel_path}] .answer-item #{idx} missing .answer-body")

    return errors


def render_pdf_with_chrome(
    browser: Path,
    html_path: Path,
    pdf_path: Path,
    user_data_dir: Path,
) -> None:
    file_uri = html_path.resolve().as_uri()
    cmd = [
        str(browser),
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-extensions",
        "--no-first-run",
        "--no-pdf-header-footer",
        f"--user-data-dir={user_data_dir}",
        f"--print-to-pdf={pdf_path}",
        file_uri,
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if proc.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(
            f"Chrome PDF generation failed (rc={proc.returncode}): {proc.stderr.strip()}"
        )


def is_portrait(w: float, h: float) -> bool:
    return A4_PORTRAIT_W[0] <= w <= A4_PORTRAIT_W[1] and A4_PORTRAIT_H[0] <= h <= A4_PORTRAIT_H[1]


def is_landscape(w: float, h: float) -> bool:
    return A4_LANDSCAPE_W[0] <= w <= A4_LANDSCAPE_W[1] and A4_LANDSCAPE_H[0] <= h <= A4_LANDSCAPE_H[1]


def verify_pdf_layout(
    pdf_path: Path,
    soup: BeautifulSoup,
    rel_path: str,
) -> tuple[list[str], int]:
    errors: list[str] = []
    doc = pymupdf.open(str(pdf_path))
    try:
        page_count = len(doc)
        if page_count == 0:
            return [f"[{rel_path}] Rendered PDF has 0 pages"], 0

        has_landscape_section = soup.select_one(".landscape-section") is not None
        saw_landscape_page = False
        page_texts: list[str] = []

        for page_idx in range(page_count):
            page = doc[page_idx]
            w, h = page.rect.width, page.rect.height
            page_no = page_idx + 1

            if is_landscape(w, h):
                saw_landscape_page = True
            elif not is_portrait(w, h):
                errors.append(
                    f"[{rel_path}] Page {page_no}: unexpected page dimensions {w:.2f}x{h:.2f}pt (expected A4)"
                )

            # Check text blocks for horizontal overflow beyond printable bounds
            # Margin is 14mm (~39.7pt). Allow minor glyph overhang down to 20pt from edge.
            blocks = page.get_text("blocks")
            for b in blocks:
                x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], b[4]
                if not str(txt).strip():
                    continue
                if x0 < 20.0 or x1 > (w - 20.0):
                    snippet = str(txt).strip().replace("\n", " ")[:40]
                    errors.append(
                        f"[{rel_path}] Page {page_no}: horizontal overflow detected "
                        f"(x0={x0:.1f}, x1={x1:.1f}, width={w:.1f}) text={snippet!r}"
                    )

            # Check non-background drawings for clipping/overflow using clip-aware bounds
            clip_stack: list[tuple[int, pymupdf.Rect]] = []
            for d in page.get_drawings(extended=True):
                lvl = int(d.get("level", 0))
                while clip_stack and clip_stack[-1][0] >= lvl:
                    clip_stack.pop()
                if d.get("type") == "clip":
                    sc = d.get("scissor")
                    if sc is not None:
                        clip_stack.append((lvl, sc))
                    continue

                rect = d.get("rect")
                if rect is None:
                    continue
                vis = pymupdf.Rect(rect)
                for _, sc in clip_stack:
                    vis &= sc
                if vis.is_empty or vis.width <= 0 or vis.height <= 0:
                    continue
                # Ignore full-page white background fill rects emitted by Chrome
                if vis.x0 <= 1.0 and vis.x1 >= (w - 1.0) and vis.y0 <= 1.0 and vis.y1 >= (h - 1.0):
                    continue
                if vis.x0 < 20.0 or vis.x1 > (w - 20.0):
                    errors.append(
                        f"[{rel_path}] Page {page_no}: drawing overflow "
                        f"(x0={vis.x0:.1f}, x1={vis.x1:.1f}, width={w:.1f})"
                    )
                    break

            page_texts.append(page.get_text("text"))

        if has_landscape_section and not saw_landscape_page:
            errors.append(
                f"[{rel_path}] HTML contains .landscape-section but PDF has no A4 landscape page"
            )

        # Verify exercises and answers never share a page, and answers are visible in PDF
        ex_sec = soup.select_one(".exercises-section")
        ans_sec = soup.select_one(".answers-section")
        if ex_sec and ans_sec:
            ex_heading = ex_sec.find(["h2", "h3"])
            ans_heading = ans_sec.find(["h2", "h3"])
            ex_page = None
            ans_page = None
            if ex_heading:
                ex_marker = ex_heading.get_text(" ", strip=True)[:18]
                for i, t in enumerate(page_texts, start=1):
                    if ex_marker and ex_marker in t.replace("\n", " "):
                        ex_page = i
                        break
            if ans_heading:
                ans_marker = ans_heading.get_text(" ", strip=True)[:18]
                for i, t in enumerate(page_texts, start=1):
                    if ans_marker and ans_marker in t.replace("\n", " "):
                        ans_page = i
                        break
            if ex_page is not None and ans_page is not None and ans_page <= ex_page:
                errors.append(
                    f"[{rel_path}] .answers-section (page {ans_page}) must start on a page after .exercises-section (page {ex_page})"
                )

            # Check that answer-body text is present in the PDF (not display:none)
            ans_bodies = ans_sec.select(".answer-body")
            all_pdf_text = "\n".join(page_texts)
            for idx, body in enumerate(ans_bodies, start=1):
                sample = re.sub(r"\s+", "", body.get_text())[:16]
                if len(sample) >= 6:
                    compact_pdf = re.sub(r"\s+", "", all_pdf_text)
                    if sample not in compact_pdf:
                        errors.append(
                            f"[{rel_path}] .answer-body #{idx} text not found in rendered PDF (check @media print visibility)"
                        )
                        break

        return errors, page_count
    finally:
        doc.close()


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Verify HTML integrity, links, and Chrome PDF layout.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Project root directory",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Allow missing curriculum files during incremental authoring",
    )
    parser.add_argument(
        "--target",
        nargs="+",
        type=Path,
        help="Verify specific HTML file(s) instead of all 30 files",
    )
    parser.add_argument(
        "--skip-chrome",
        action="store_true",
        help="Skip Headless Chrome PDF rendering check",
    )
    args = parser.parse_args()

    root: Path = args.root.resolve()
    master_path = root / "specs" / "curriculum-master.json"
    if not master_path.exists():
        print(f"ERROR: curriculum-master.json not found at {master_path}", file=sys.stderr)
        return 1

    master: dict[str, Any] = json.loads(master_path.read_text(encoding="utf-8"))
    curriculum_paths = {(root / entry["path"]).resolve() for entry in master.get("files", [])}

    target_files: list[Path] = []
    if args.target:
        for p in args.target:
            target_files.append(p if p.is_absolute() else (root / p))
    else:
        target_files.append(root / "index.html")
        for entry in master.get("files", []):
            target_files.append(root / entry["path"])

    browser = None if args.skip_chrome else find_browser()
    errors: list[str] = []
    pending_links: list[str] = []
    checked = 0
    missing = 0
    total_pdf_pages = 0

    tmp_dir = Path(tempfile.mkdtemp(prefix="boki_verify_"))
    try:
        for idx, html_path in enumerate(target_files):
            try:
                rel_path = str(html_path.resolve().relative_to(root)).replace("\\", "/")
            except ValueError:
                rel_path = str(html_path)

            if not html_path.exists():
                missing += 1
                if not args.allow_partial:
                    errors.append(f"[{rel_path}] Required file missing")
                continue

            checked += 1
            try:
                html_text = html_path.read_text(encoding="utf-8")
            except UnicodeDecodeError as exc:
                errors.append(f"[{rel_path}] Invalid UTF-8 encoding: {exc}")
                continue

            soup = BeautifulSoup(html_text, "html.parser")
            errors.extend(check_html_structure(html_text, soup, rel_path))

            link_errs, link_pend = check_local_links(
                soup, html_path, root, rel_path, curriculum_paths, args.allow_partial
            )
            errors.extend(link_errs)
            pending_links.extend(link_pend)

            is_chapter = (
                html_path.parent.name == "chapters"
                or html_path.name == "component-showcase.html"
            )
            errors.extend(check_chapter_components(soup, html_path, rel_path, is_chapter))

            if browser is not None:
                pdf_out = tmp_dir / f"check_{idx}.pdf"
                profile_dir = tmp_dir / f"profile_{idx}"
                profile_dir.mkdir(parents=True, exist_ok=True)
                try:
                    render_pdf_with_chrome(browser, html_path, pdf_out, profile_dir)
                    pdf_errs, pages = verify_pdf_layout(pdf_out, soup, rel_path)
                    errors.extend(pdf_errs)
                    total_pdf_pages += pages
                except Exception as exc:
                    errors.append(f"[{rel_path}] Chrome/PDF verification error: {exc}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print("=== HTML & Print Layout Verification Summary ===")
    print(f"Files checked     : {checked} (missing: {missing})")
    print(f"PDF pages checked : {total_pdf_pages}")
    if pending_links:
        print(f"Pending links     : {len(pending_links)} (allowed by --allow-partial)")
    if errors:
        print(f"Errors ({len(errors)}):")
        for e in errors:
            print(f"  ERR: {e}")
        print("Result: FAIL")
        return 1

    print("Result: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
