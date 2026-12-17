#!/usr/bin/env python3
"""Verify accounting correctness, syllabus compliance, and mock exam weights."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup, Tag

FORBIDDEN_TERMS = [
    "割賦販売",
    "試用販売",
    "委託販売",
    "未着品",
    "三伝票",
    "五伝票",
    "大陸式",
]

PLACEHOLDER_RE = re.compile(r"(?i)(?:\bxxx+\b|○○|TBD|未定|\?\?+|[？?])")
YEN_INT_RE = re.compile(r"^\d+$")
QUESTION_WEIGHT_RE = re.compile(r"第\s*([1-5１-５])\s*問[^0-9]{0,40}?(\d+)\s*点")
POINTS_ATTR_RE = re.compile(r"(\d+)\s*点")


def configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def normalize_digits(text: str) -> str:
    trans = str.maketrans("０１２３４５６７８９", "0123456789")
    return text.translate(trans)


def parse_yen(raw_text: str) -> tuple[int, bool]:
    """Parse a yen cell into (amount, is_empty). Raises ValueError on invalid/placeholder text."""
    text = raw_text.strip()
    if not text or text in {"-", "—", "―", "–", "－"}:
        return 0, True

    if PLACEHOLDER_RE.search(text):
        raise ValueError(f"placeholder value found: {text!r}")

    cleaned = normalize_digits(text)
    cleaned = re.sub(r"[\s,\u00a0円¥￥]", "", cleaned)
    if not cleaned:
        return 0, True

    if not YEN_INT_RE.match(cleaned):
        raise ValueError(f"non-integer or invalid yen amount: {raw_text.strip()!r}")

    return int(cleaned), False


def get_table_rows(table: Tag) -> list[Tag]:
    tbody = table.find("tbody")
    if tbody:
        return [tr for tr in tbody.find_all("tr", recursive=False)]
    rows: list[Tag] = []
    for tr in table.find_all("tr"):
        if tr.find_parent("thead") is not None:
            continue
        if tr.find("th") is not None and tr.find("td") is None:
            continue
        rows.append(tr)
    return rows


def check_journal_entry(je: Tag, idx: int, rel_path: str) -> list[str]:
    errors: list[str] = []
    header = je.select_one(".je-header")
    label = header.get_text(" ", strip=True) if header else f".journal-entry #{idx}"

    full_text = je.get_text(" ", strip=True)
    if PLACEHOLDER_RE.search(full_text):
        errors.append(f"[{rel_path}] {label}: placeholder text detected in .journal-entry")

    table = je.find("table")
    if not table:
        errors.append(f"[{rel_path}] {label}: missing <table> inside .journal-entry")
        return errors

    rows = get_table_rows(table)
    if not rows:
        errors.append(f"[{rel_path}] {label}: no data rows in .journal-entry")
        return errors

    debit_sum = 0
    credit_sum = 0
    total_rows: list[tuple[int, int]] = []

    for row_idx, tr in enumerate(rows, start=1):
        classes = tr.get("class") or []
        tds = tr.find_all("td", recursive=False)
        if len(tds) != 4:
            errors.append(
                f"[{rel_path}] {label} row {row_idx}: expected 4 <td> cells, found {len(tds)}"
            )
            continue

        d_acct = tds[0].get_text(" ", strip=True)
        d_amt_raw = tds[1].get_text(" ", strip=True)
        c_acct = tds[2].get_text(" ", strip=True)
        c_amt_raw = tds[3].get_text(" ", strip=True)

        is_total_row = "je-total" in classes or (
            "合計" in d_acct and "合計" in c_acct
        )

        try:
            d_amt, d_empty = parse_yen(d_amt_raw)
        except ValueError as exc:
            errors.append(f"[{rel_path}] {label} row {row_idx} debit: {exc}")
            d_amt, d_empty = 0, True

        try:
            c_amt, c_empty = parse_yen(c_amt_raw)
        except ValueError as exc:
            errors.append(f"[{rel_path}] {label} row {row_idx} credit: {exc}")
            c_amt, c_empty = 0, True

        if is_total_row:
            total_rows.append((d_amt, c_amt))
            continue

        if d_amt > 0 and not d_acct:
            errors.append(f"[{rel_path}] {label} row {row_idx}: debit amount {d_amt} without account name")
        if d_acct and d_empty:
            errors.append(f"[{rel_path}] {label} row {row_idx}: debit account {d_acct!r} without amount")
        if c_amt > 0 and not c_acct:
            errors.append(f"[{rel_path}] {label} row {row_idx}: credit amount {c_amt} without account name")
        if c_acct and c_empty:
            errors.append(f"[{rel_path}] {label} row {row_idx}: credit account {c_acct!r} without amount")

        debit_sum += d_amt
        credit_sum += c_amt

    if debit_sum <= 0:
        errors.append(f"[{rel_path}] {label}: debit sum must be > 0 (got {debit_sum})")
    if debit_sum != credit_sum:
        errors.append(
            f"[{rel_path}] {label}: unbalanced journal entry (debit={debit_sum:,}, credit={credit_sum:,})"
        )

    for tot_d, tot_c in total_rows:
        if tot_d != debit_sum or tot_c != credit_sum or tot_d != tot_c:
            errors.append(
                f"[{rel_path}] {label}: .je-total mismatch "
                f"(row=({tot_d:,}, {tot_c:,}) vs computed=({debit_sum:,}, {credit_sum:,}))"
            )

    return errors


def check_t_account(ta: Tag, idx: int, rel_path: str) -> tuple[list[str], bool]:
    """Validate .t-account closing totals if .t-total is present. Returns (errors, had_t_total)."""
    errors: list[str] = []
    title_el = ta.select_one(".t-account-title")
    label = title_el.get_text(" ", strip=True) if title_el else f".t-account #{idx}"

    if PLACEHOLDER_RE.search(ta.get_text(" ", strip=True)):
        errors.append(f"[{rel_path}] {label}: placeholder text detected in .t-account")

    table = ta.find("table")
    if not table:
        return errors, False

    rows = get_table_rows(table)
    has_total = any("t-total" in (tr.get("class") or []) for tr in rows)
    if not has_total:
        return errors, False

    left_sum = 0
    right_sum = 0
    total_pairs: list[tuple[int, int]] = []

    for row_idx, tr in enumerate(rows, start=1):
        classes = tr.get("class") or []
        tds = tr.find_all("td", recursive=False)
        if len(tds) != 6:
            errors.append(
                f"[{rel_path}] {label} row {row_idx}: expected 6 <td> cells in .t-account, found {len(tds)}"
            )
            continue

        try:
            l_amt, _ = parse_yen(tds[2].get_text(" ", strip=True))
        except ValueError as exc:
            errors.append(f"[{rel_path}] {label} row {row_idx} left: {exc}")
            l_amt = 0

        try:
            r_amt, _ = parse_yen(tds[5].get_text(" ", strip=True))
        except ValueError as exc:
            errors.append(f"[{rel_path}] {label} row {row_idx} right: {exc}")
            r_amt = 0

        if "t-total" in classes:
            total_pairs.append((l_amt, r_amt))
        else:
            left_sum += l_amt
            right_sum += r_amt

    if left_sum != right_sum:
        errors.append(
            f"[{rel_path}] {label}: closed .t-account unbalanced (left={left_sum:,}, right={right_sum:,})"
        )
    for tl, tr_val in total_pairs:
        if tl != left_sum or tr_val != right_sum or tl != tr_val:
            errors.append(
                f"[{rel_path}] {label}: .t-total mismatch "
                f"(row=({tl:,}, {tr_val:,}) vs computed=({left_sum:,}, {right_sum:,}))"
            )

    return errors, True


def check_mock_exam_weights(soup: BeautifulSoup, rel_path: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    weights: dict[int, int] = {}

    # Priority 1: explicit data-question / data-points attributes
    for el in soup.select("[data-points]"):
        raw_pts = el.get("data-points", "")
        raw_q = el.get("data-question", "")
        try:
            pts = int(normalize_digits(str(raw_pts)))
            q_num = int(normalize_digits(str(raw_q))) if raw_q else 0
            if 1 <= q_num <= 5:
                weights[q_num] = pts
        except ValueError:
            pass

    # Priority 2: parse headings / titles like "第1問：...（20点）"
    if len(weights) < 5:
        candidates = soup.select("h2, h3, .exercise-title, .exam-question-header")
        for el in candidates:
            txt = normalize_digits(el.get_text(" ", strip=True))
            m = QUESTION_WEIGHT_RE.search(txt)
            if m:
                q_num = int(m.group(1))
                pts = int(m.group(2))
                weights.setdefault(q_num, pts)

    if not weights:
        warnings.append(f"[{rel_path}] Could not parse question weights (第1問〜第5問 ...点)")
        return errors, warnings

    total = sum(weights.values())
    if total != 100:
        errors.append(
            f"[{rel_path}] Mock exam weights sum to {total}, expected 100 (parsed={weights})"
        )

    if all(q in weights for q in (1, 2, 3, 4, 5)):
        com = weights[1] + weights[2] + weights[3]
        ind = weights[4] + weights[5]
        if com != 60 or ind != 40:
            errors.append(
                f"[{rel_path}] Mock exam split Commercial={com}, Industrial={ind}; expected 60 / 40"
            )

    return errors, warnings


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Verify accounting rules across HTML textbook files.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Project root directory",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Skip missing curriculum files instead of failing",
    )
    parser.add_argument(
        "--target",
        nargs="+",
        type=Path,
        help="Verify specific HTML file(s) instead of full curriculum",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit summary as JSON",
    )
    args = parser.parse_args()

    root: Path = args.root.resolve()
    master_path = root / "specs" / "curriculum-master.json"
    if not master_path.exists():
        print(f"ERROR: curriculum-master.json not found at {master_path}", file=sys.stderr)
        return 1

    master: dict[str, Any] = json.loads(master_path.read_text(encoding="utf-8"))

    target_files: list[Path] = []
    if args.target:
        for p in args.target:
            target_files.append(p if p.is_absolute() else (root / p))
    else:
        for entry in master.get("files", []):
            target_files.append(root / entry["path"])

    errors: list[str] = []
    warnings: list[str] = []
    checked_files = 0
    missing_files = 0
    je_count = 0
    ta_closed_count = 0
    forbidden_hits = 0

    for file_path in target_files:
        try:
            rel_path = str(file_path.resolve().relative_to(root)).replace("\\", "/")
        except ValueError:
            rel_path = str(file_path)

        if not file_path.exists():
            missing_files += 1
            if not args.allow_partial:
                errors.append(f"[{rel_path}] File missing")
            continue

        checked_files += 1
        html_text = file_path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html_text, "html.parser")

        # 1. Check .journal-entry blocks
        jes = soup.select(".journal-entry")
        for idx, je in enumerate(jes, start=1):
            je_count += 1
            errors.extend(check_journal_entry(je, idx, rel_path))

        # 2. Check .t-account closing totals
        tas = soup.select(".t-account")
        for idx, ta in enumerate(tas, start=1):
            ta_errs, had_total = check_t_account(ta, idx, rel_path)
            if had_total:
                ta_closed_count += 1
            errors.extend(ta_errs)

        # 3. Check forbidden outdated syllabus terms
        visible_text = soup.get_text(" ", strip=True)
        for term in FORBIDDEN_TERMS:
            if term in visible_text:
                forbidden_hits += 1
                errors.append(f"[{rel_path}] Forbidden legacy syllabus term found: {term!r}")

        # 4. Check mock exam weights
        if file_path.name in {"mock_exam_01.html", "mock_exam_02.html"}:
            m_errs, m_warns = check_mock_exam_weights(soup, rel_path)
            errors.extend(m_errs)
            warnings.extend(m_warns)

    summary = {
        "checked_files": checked_files,
        "missing_files": missing_files,
        "journal_entries_verified": je_count,
        "t_accounts_closed_verified": ta_closed_count,
        "forbidden_term_hits": forbidden_hits,
        "warnings": warnings,
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print("=== Accounting Verification Summary ===")
        print(f"Files checked          : {checked_files} (missing: {missing_files})")
        print(f"Journal entries checked: {je_count}")
        print(f"Closed T-accounts      : {ta_closed_count}")
        print(f"Forbidden term hits    : {forbidden_hits}")
        if warnings:
            print(f"Warnings ({len(warnings)}):")
            for w in warnings:
                print(f"  WARN: {w}")
        if errors:
            print(f"Errors ({len(errors)}):")
            for e in errors:
                print(f"  ERR : {e}")
        print(f"Result: {summary['status']}")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
