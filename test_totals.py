import unittest

import product
from totals import summarize_gaps


class TotalsTests(unittest.TestCase):
    def test_normal_mixed_gaps(self):
        self.assertEqual(summarize_gaps([100, 500, -300]), (600, 300))

    def test_empty_list(self):
        self.assertEqual(summarize_gaps([]), (0, 0))

    def test_only_shorts(self):
        self.assertEqual(summarize_gaps([50, 50]), (100, 0))

    def test_only_excess(self):
        self.assertEqual(summarize_gaps([-70]), (0, 70))

    def test_zero_gap_ignored(self):
        self.assertEqual(summarize_gaps([0, 100]), (100, 0))

    def test_short_and_excess_do_not_cancel(self):
        self.assertEqual(summarize_gaps([100, -100]), (100, 100))

    def test_empty_exceptions_in_product_evaluate(self):
        data = {
            "events": [["A", "A-01", "1000"], ["B", "B-01", "1000"]],
            "settled": [["S-01", "A", "500"], ["S-02", "A", "500"], ["S-03", "B", "1000"]],
            "refunds": [["A", "1000", "0"], ["B", "1000", "200"]],
        }
        tables = product.evaluate(data)
        self.assertEqual(tables[0][0], "Total outstanding")
        self.assertEqual(
            tables[0][2],
            [("Total short (paise)", 0), ("Total excess (paise)", 0)],
        )


if __name__ == "__main__":
    unittest.main()

