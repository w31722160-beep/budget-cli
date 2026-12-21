import unittest

from budget import add, connect, report, set_limit, to_cents


class BudgetTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")

    def tearDown(self):
        self.db.close()

    def test_exact_money(self):
        add(self.db, "0.10", "Food", day="2026-12-01")
        add(self.db, "0.20", "food", day="2026-12-02")
        self.assertEqual(report(self.db, "2026-12"), [("food", 30, None)])

    def test_months_and_limits(self):
        set_limit(self.db, "rent", "100")
        add(self.db, "150", "rent", day="2026-11-30")
        self.assertEqual(report(self.db, "2026-12"), [("rent", 0, 10000)])
        self.assertEqual(report(self.db, "2026-11"), [("rent", 15000, 10000)])

    def test_bad_amounts(self):
        for bad in ("0", "-1", "1.005", "abc", "nan", "inf"):
            with self.assertRaises(ValueError):
                to_cents(bad)


if __name__ == "__main__":
    unittest.main()
