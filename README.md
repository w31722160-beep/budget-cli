# budget-cli

By William Lovequist

Track spending against monthly category limits. Python 3.8+, stored locally in SQLite.

```bash
python3 budget.py limit food 300
python3 budget.py add 12.50 food --note lunch
python3 budget.py report
python3 -m unittest
```

Amounts are stored as whole cents, so totals never drift. `budget.db` is git-ignored.
