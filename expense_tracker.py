"""A small, local SQLite expense tracker."""

import argparse
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, DecimalException
import re
import sqlite3


def parse_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("date must use YYYY-MM-DD format")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise ValueError("date must be a real calendar date") from error


def parse_amount(value):
    try:
        amount = Decimal(value)
    except DecimalException as error:
        raise ValueError("amount must be a number with at most two decimal places") from error
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be a positive number")
    if amount > Decimal(2**63 - 1) / 100:
        raise ValueError("amount is too large to store")
    try:
        cents = amount * 100
    except DecimalException as error:
        raise ValueError("amount must have at most two decimal places") from error
    if cents <= 0:
        raise ValueError("amount must be at least 0.01")
    if cents != cents.to_integral_value():
        raise ValueError("amount must have at most two decimal places")
    return int(cents)


def format_amount(cents):
    return f"{cents // 100}.{cents % 100:02d}"


@contextmanager
def open_database(path):
    connection = sqlite3.connect(path)
    try:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                    description TEXT NOT NULL DEFAULT ''
                )
                """
            )
            yield connection
    finally:
        connection.close()


def add_expense(args):
    expense_date = parse_date(args.date)
    amount_cents = parse_amount(args.amount)
    category = args.category.strip()
    if not category:
        raise ValueError("category cannot be empty")
    description = args.description.strip()

    with open_database(args.db) as connection:
        cursor = connection.execute(
            "INSERT INTO expenses (date, category, amount_cents, description) "
            "VALUES (?, ?, ?, ?)",
            (expense_date, category, amount_cents, description),
        )
    print(f"Added expense #{cursor.lastrowid}.")


def list_expenses(args):
    with open_database(args.db) as connection:
        expenses = connection.execute(
            "SELECT id, date, category, amount_cents, description "
            "FROM expenses ORDER BY date, id"
        ).fetchall()

    if not expenses:
        print("No expenses found.")
        return
    print("ID  DATE        CATEGORY       AMOUNT  DESCRIPTION")
    for expense_id, expense_date, category, amount_cents, description in expenses:
        print(
            f"{expense_id:<3} {expense_date:<11} {category:<14} "
            f"{format_amount(amount_cents):>6}  {description}"
        )


def summarize_expenses(args):
    with open_database(args.db) as connection:
        categories = connection.execute(
            "SELECT category, SUM(amount_cents) FROM expenses "
            "GROUP BY category ORDER BY category"
        ).fetchall()
        months = connection.execute(
            "SELECT substr(date, 1, 7), SUM(amount_cents) FROM expenses "
            "GROUP BY substr(date, 1, 7) ORDER BY substr(date, 1, 7)"
        ).fetchall()

    if not categories:
        print("No expenses found.")
        return

    print("Totals by category:")
    for category, total_cents in categories:
        print(f"  {category}: {format_amount(total_cents)}")
    print("Totals by month:")
    for month, total_cents in months:
        print(f"  {month}: {format_amount(total_cents)}")


def build_parser():
    parser = argparse.ArgumentParser(description="Track expenses in a local SQLite database.")
    parser.add_argument(
        "--db",
        default="expenses.db",
        help="database file path (default: expenses.db in the current directory)",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="record an expense")
    add_parser.add_argument("--date", required=True, help="expense date in YYYY-MM-DD format")
    add_parser.add_argument("--amount", required=True, help="positive amount with up to 2 decimals")
    add_parser.add_argument("--category", required=True, help="expense category")
    add_parser.add_argument("--description", default="", help="optional short description")
    add_parser.set_defaults(run=add_expense)

    list_parser = commands.add_parser("list", help="show all recorded expenses")
    list_parser.set_defaults(run=list_expenses)

    summary_parser = commands.add_parser("summary", help="show totals by category and month")
    summary_parser.set_defaults(run=summarize_expenses)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except (ValueError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
