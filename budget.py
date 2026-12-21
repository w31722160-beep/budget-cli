"""Track spending and monthly category limits from the terminal."""
import argparse
import datetime
import sqlite3
from decimal import Decimal, InvalidOperation


def to_cents(text):
    """Parse money exactly; floats would drift."""
    try:
        value = Decimal(text) * 100
        if not value.is_finite() or value <= 0 or value != value.to_integral_value():
            raise ValueError
    except (InvalidOperation, ValueError):
        raise ValueError(f"not a positive amount with at most 2 decimals: {text}")
    return int(value)


def connect(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS expenses (day TEXT, category TEXT, cents INTEGER, note TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS limits (category TEXT PRIMARY KEY, cents INTEGER)")
    return db


def add(db, amount, category, note="", day=None):
    day = datetime.date.fromisoformat(day).isoformat() if day else datetime.date.today().isoformat()
    with db:
        db.execute("INSERT INTO expenses VALUES (?, ?, ?, ?)",
                   (day, category.lower(), to_cents(amount), note))


def set_limit(db, category, amount):
    with db:
        db.execute("INSERT OR REPLACE INTO limits VALUES (?, ?)", (category.lower(), to_cents(amount)))


def report(db, month):
    """Return (category, spent_cents, limit_cents or None) rows for a YYYY-MM month."""
    datetime.datetime.strptime(month, "%Y-%m")
    spent = dict(db.execute("SELECT category, SUM(cents) FROM expenses "
                            "WHERE substr(day, 1, 7) = ? GROUP BY category", (month,)))
    limits = dict(db.execute("SELECT category, cents FROM limits"))
    return [(c, spent.get(c, 0), limits.get(c)) for c in sorted(set(spent) | set(limits))]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="budget.db")
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add")
    a.add_argument("amount")
    a.add_argument("category")
    a.add_argument("--note", default="")
    a.add_argument("--date")
    lim = sub.add_parser("limit")
    lim.add_argument("category")
    lim.add_argument("amount")
    r = sub.add_parser("report")
    r.add_argument("--month", default=datetime.date.today().strftime("%Y-%m"))
    args = p.parse_args(argv)
    db = connect(args.db)
    try:
        if args.command == "add":
            add(db, args.amount, args.category, args.note, args.date)
        elif args.command == "limit":
            set_limit(db, args.category, args.amount)
        else:
            for category, spent, limit in report(db, args.month):
                line = f"{category:<15}{spent / 100:>10.2f}"
                if limit is not None:
                    line += f" of {limit / 100:.2f}" + ("  OVER" if spent > limit else "")
                print(line)
    except ValueError as e:
        p.error(str(e))
    finally:
        db.close()


if __name__ == "__main__":
    main()
