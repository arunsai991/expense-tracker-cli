# Expense Tracker CLI

A beginner-friendly command-line expense tracker written for Python 3. It stores
expenses locally in SQLite and uses only the Python standard library. The
project uses synthetic sample expenses only: it makes no network calls and does
not connect to financial accounts.

This code was generated with GitHub Copilot as an AI-assisted learning project.

## Setup

Install Python 3; no packages or virtual environment are required. From this
directory, run the program with `python3 expense_tracker.py`. The default
database, `expenses.db`, is created in the current directory the first time a
command runs. Use `--db PATH` before the command to select another database.

## Example commands

```text
python3 expense_tracker.py add --date 2025-03-08 --amount 12.50 --category Food --description "Sample lunch"
python3 expense_tracker.py add --date 2025-03-09 --amount 4.25 --category Transport
python3 expense_tracker.py list
python3 expense_tracker.py summary
python3 expense_tracker.py --db ./demo.db list
```

`add` requires a real date in `YYYY-MM-DD` form, a positive amount with at most
two decimal places, and a non-empty category. `list` displays entries ordered by
date. `summary` prints totals grouped by category and by calendar month.

## Data format

Entries are stored in the `expenses` table in the SQLite database. Each row has
an integer ID, an ISO-formatted date, a category, an optional description, and
an `amount_cents` integer. For example, an amount of `12.50` is stored as `1250`
cents, avoiding floating-point rounding in money calculations.

## Limitations

This is a small learning project, not accounting or tax software. It assumes
one local user and one currency, does not support editing or deleting entries,
and does not encrypt the database. Keep the database file private and make
backups if needed. No live or real financial data is included.

## Tests

Run the standard-library tests from this directory:

```text
python3 -m unittest
```
