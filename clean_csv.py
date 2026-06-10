#!/usr/bin/env python3
"""clean_csv.py - clean a messy clients CSV file.

Usage:
    python clean_csv.py <path_to_csv>

What it does:
    * removes fully empty rows
    * removes exact duplicate rows
    * normalizes city names to Title case (KYIV / kyiv / kYiv -> Kyiv)
    * flags rows with an invalid email (adds an `email_valid` column)
    * normalizes `amount` to a number (comma -> dot, strips spaces)

The cleaned data is written to a NEW file "<stem>_clean.csv" next to the
input (e.g. clients.csv -> clients_clean.csv). The original is never modified.
At the end it prints a short report.
"""

import sys
import csv
import re
from pathlib import Path

# Basic email check: something@something.something, no spaces or extra '@'.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_blank_row(row: list[str]) -> bool:
    """True if the row is empty or contains only blank cells."""
    return all((cell is None or cell.strip() == "") for cell in row)


def normalize_city(city: str) -> str:
    """Trim and convert to Title case: 'KYIV' / 'kyiv' -> 'Kyiv'."""
    return city.strip().title()


def normalize_amount(value: str) -> str:
    """Convert a messy amount to a plain number string with 2 decimals.

    Handles thousands/typo spaces ('2 500') and comma decimals ('1500,75').
    Returns '' if empty and the original trimmed text if it cannot be parsed.
    """
    s = value.strip().replace(" ", "").replace(" ", "")  # drop spaces (incl. NBSP)
    s = s.replace(",", ".")
    if s == "":
        return ""
    try:
        return f"{float(s):.2f}"
    except ValueError:
        return value.strip()  # leave unparseable values untouched


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email.strip()))


def clean(src: Path) -> dict:
    """Clean the CSV and write the result. Returns report statistics."""
    with src.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))

    if not rows:
        raise ValueError("file is empty")

    header = [h.strip() for h in rows[0]]
    data = rows[1:]
    total_before = len(data)

    # 1) drop blank rows
    non_blank = [r for r in data if not is_blank_row(r)]
    empty_removed = total_before - len(non_blank)

    # 2) drop exact duplicates (compared on trimmed raw cell values)
    seen: set[tuple[str, ...]] = set()
    unique: list[list[str]] = []
    duplicates_removed = 0
    for r in non_blank:
        key = tuple(c.strip() for c in r)
        if key in seen:
            duplicates_removed += 1
            continue
        seen.add(key)
        unique.append(r)

    # 3) normalize fields and flag invalid emails
    cleaned: list[list[str]] = []
    invalid_emails = 0
    for r in unique:
        name = r[0].strip() if len(r) > 0 else ""
        email = r[1].strip() if len(r) > 1 else ""
        city = r[2].strip() if len(r) > 2 else ""
        amount = r[3].strip() if len(r) > 3 else ""

        email_ok = is_valid_email(email)
        if not email_ok:
            invalid_emails += 1

        cleaned.append([
            name,
            email,
            normalize_city(city),
            normalize_amount(amount),
            "True" if email_ok else "False",
        ])

    # 4) write to a new file, never touching the original
    dst = src.with_name(f"{src.stem}_clean.csv")
    with dst.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header + ["email_valid"])
        writer.writerows(cleaned)

    return {
        "source": src.resolve(),
        "output": dst.resolve(),
        "rows_before": total_before,
        "empty_removed": empty_removed,
        "duplicates_removed": duplicates_removed,
        "rows_after": len(cleaned),
        "invalid_emails": invalid_emails,
    }


def print_report(stats: dict) -> None:
    print("CSV cleaning report")
    print("=" * 46)
    print(f"Source: {stats['source']}")
    print(f"Output: {stats['output']}")
    print("-" * 46)
    print(f"Rows before:           {stats['rows_before']:>4}")
    print(f"Empty rows removed:    {stats['empty_removed']:>4}")
    print(f"Duplicates removed:    {stats['duplicates_removed']:>4}")
    print(f"Rows after cleaning:   {stats['rows_after']:>4}")
    print(f"Invalid emails flagged:{stats['invalid_emails']:>4}")
    print("=" * 46)


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if len(argv) != 1:
        print("Usage: python clean_csv.py <path_to_csv>")
        return 1

    src = Path(argv[0]).expanduser()
    if not src.exists():
        print(f"Error: file not found - {src}")
        return 1
    if not src.is_file():
        print(f"Error: not a file - {src}")
        return 1

    try:
        stats = clean(src)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1

    print_report(stats)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
