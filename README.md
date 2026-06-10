# CSV Cleaner

A small command-line tool that turns a messy clients CSV into a clean,
analysis-ready one. It removes duplicates and blank rows, normalizes city
names and amounts, flags invalid emails, and **always writes a new file** —
the original is never modified.

No third-party dependencies: it runs on a stock Python install using only the
standard library.

## What it cleans

Given a CSV with columns `name, email, city, amount`, the tool:

- **Removes fully empty rows.**
- **Removes exact duplicate rows.**
- **Normalizes city names** to Title case (`NEW YORK` / `new york` → `New York`).
- **Normalizes `amount` to a number** — strips stray spaces and converts a
  comma decimal to a dot (`2 500` → `2500.00`, `1500,75` → `1500.75`).
- **Flags invalid emails** by adding an `email_valid` column (`True` / `False`)
  instead of deleting those rows.

The result is written to `<name>_clean.csv` next to the input file.

## Before / after

Input (`sample_data/clients.csv`, excerpt):

```
name,email,city,amount
Mary Johnson,mary.j@yahoo.com,new york,2 500
James Brown,james.browngmail.com,Los Angeles,"1500,75"
Patricia Davis,patricia.davis@gmail.com,NEW YORK,3200.00
```

Output (`sample_data/clients_clean.csv`, excerpt):

```
name,email,city,amount,email_valid
Mary Johnson,mary.j@yahoo.com,New York,2500.00,True
James Brown,james.browngmail.com,Los Angeles,1500.75,False
Patricia Davis,patricia.davis@gmail.com,New York,3200.00,True
```

## Requirements

- Python 3.9+
- No external packages (standard library only)

## Usage

```bash
python clean_csv.py <path_to_csv>
```

Try it on the bundled sample:

```bash
python clean_csv.py sample_data/clients.csv
```

It prints a short report when finished:

```
CSV cleaning report
==============================================
Rows before:             30
Empty rows removed:       2
Duplicates removed:       4
Rows after cleaning:     24
Invalid emails flagged:   3
==============================================
```

## Files

| File                          | Purpose                                  |
|-------------------------------|------------------------------------------|
| `clean_csv.py`                | The cleaning script                      |
| `sample_data/clients.csv`     | Example messy input                      |
| `sample_data/clients_clean.csv` | Example cleaned output                 |
| `.gitignore`                  | Ignore caches, virtual envs, temp files  |
| `README.md`                   | This file                                |

## Notes

- Invalid emails are **flagged, not removed**, so nothing is silently lost —
  filter on `email_valid == False` to review them.
- Duplicate detection compares the full row, so genuinely distinct customers
  are kept even if some fields match.
- Amounts are normalized to two decimals for a consistent numeric format.
