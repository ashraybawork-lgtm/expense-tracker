#!/usr/bin/env python3
"""Expense Tracker CLI - track spending from the terminal, stored in SQLite."""

import argparse
import csv
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path.home() / ".expense_tracker.db"


def get_conn(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            note TEXT DEFAULT ''
        )"""
    )
    return conn


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise argparse.ArgumentTypeError("Date must be in YYYY-MM-DD format")


def positive_amount(value):
    try:
        amount = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Amount must be a number")
    if amount <= 0:
        raise argparse.ArgumentTypeError("Amount must be greater than 0")
    return amount


def add_expense(conn, amount, category, note="", when=None):
    when = when or date.today().strftime("%Y-%m-%d")
    cur = conn.execute(
        "INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
        (when, category.lower(), amount, note),
    )
    conn.commit()
    return cur.lastrowid


def list_expenses(conn, category=None, month=None):
    query, params = "SELECT * FROM expenses WHERE 1=1", []
    if category:
        query += " AND category = ?"
        params.append(category.lower())
    if month:
        query += " AND substr(date, 1, 7) = ?"
        params.append(month)
    query += " ORDER BY date DESC, id DESC"
    return conn.execute(query, params).fetchall()


def edit_expense(conn, expense_id, amount=None, category=None, note=None, when=None):
    row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if not row:
        return False
    conn.execute(
        "UPDATE expenses SET amount=?, category=?, note=?, date=? WHERE id=?",
        (
            amount if amount is not None else row["amount"],
            category.lower() if category else row["category"],
            note if note is not None else row["note"],
            when or row["date"],
            expense_id,
        ),
    )
    conn.commit()
    return True


def delete_expense(conn, expense_id):
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    return cur.rowcount > 0


def monthly_summary(conn, month):
    rows = conn.execute(
        """SELECT category, SUM(amount) AS total, COUNT(*) AS count
           FROM expenses WHERE substr(date, 1, 7) = ?
           GROUP BY category ORDER BY total DESC""",
        (month,),
    ).fetchall()
    return rows


def export_csv(conn, path):
    rows = conn.execute("SELECT * FROM expenses ORDER BY date").fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "date", "category", "amount", "note"])
        for r in rows:
            writer.writerow([r["id"], r["date"], r["category"], r["amount"], r["note"]])
    return len(rows)


def print_table(rows):
    if not rows:
        print("No expenses found.")
        return
    print(f"{'ID':<5}{'Date':<12}{'Category':<14}{'Amount':>10}  Note")
    print("-" * 55)
    for r in rows:
        print(f"{r['id']:<5}{r['date']:<12}{r['category']:<14}{r['amount']:>10.2f}  {r['note']}")
    print("-" * 55)
    print(f"{'Total':<31}{sum(r['amount'] for r in rows):>10.2f}")


def build_parser():
    p = argparse.ArgumentParser(description="Track your expenses from the terminal.")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add", help="Add an expense")
    a.add_argument("amount", type=positive_amount)
    a.add_argument("category")
    a.add_argument("-n", "--note", default="")
    a.add_argument("-d", "--date", type=parse_date)

    l = sub.add_parser("list", help="List expenses")
    l.add_argument("-c", "--category")
    l.add_argument("-m", "--month", help="Filter by month, e.g. 2026-12")

    e = sub.add_parser("edit", help="Edit an expense")
    e.add_argument("id", type=int)
    e.add_argument("-a", "--amount", type=positive_amount)
    e.add_argument("-c", "--category")
    e.add_argument("-n", "--note")
    e.add_argument("-d", "--date", type=parse_date)

    d = sub.add_parser("delete", help="Delete an expense")
    d.add_argument("id", type=int)

    s = sub.add_parser("summary", help="Monthly summary by category")
    s.add_argument("-m", "--month", default=date.today().strftime("%Y-%m"))

    x = sub.add_parser("export", help="Export all expenses to CSV")
    x.add_argument("path", nargs="?", default="expenses.csv")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = get_conn()

    if args.command == "add":
        new_id = add_expense(conn, args.amount, args.category, args.note, args.date)
        print(f"Added expense #{new_id}")
    elif args.command == "list":
        print_table(list_expenses(conn, args.category, args.month))
    elif args.command == "edit":
        ok = edit_expense(conn, args.id, args.amount, args.category, args.note, args.date)
        print("Updated." if ok else f"No expense with id {args.id}")
        return 0 if ok else 1
    elif args.command == "delete":
        ok = delete_expense(conn, args.id)
        print("Deleted." if ok else f"No expense with id {args.id}")
        return 0 if ok else 1
    elif args.command == "summary":
        rows = monthly_summary(conn, args.month)
        if not rows:
            print(f"No expenses for {args.month}.")
        else:
            total = sum(r["total"] for r in rows)
            print(f"Summary for {args.month}")
            for r in rows:
                pct = r["total"] / total * 100
                bar = "#" * int(pct / 5)
                print(f"{r['category']:<14}{r['total']:>10.2f}  {pct:5.1f}%  {bar}")
            print(f"{'TOTAL':<14}{total:>10.2f}")
    elif args.command == "export":
        n = export_csv(conn, args.path)
        print(f"Exported {n} expenses to {args.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
