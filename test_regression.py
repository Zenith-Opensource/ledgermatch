import unittest
import workflows


class RegressionTests(unittest.TestCase):
    def test_net_empty_events(self):
        # Boundary case: koi event hi nahi hai
        self.assertEqual(workflows.net([]), 0)

    def test_net_duplicate_negative_refund(self):
        # Boundary case: negative refund event do baar aaye to ek hi baar count ho
        self.assertEqual(
            workflows.net([("cap-1", 1000), ("ref-1", -250), ("ref-1", -250)]),
            750,
        )

    def test_state_boundaries(self):
        self.assertEqual(workflows.state(100, 0), "captured")
        self.assertEqual(workflows.state(100, 1), "partial")
        self.assertEqual(workflows.state(100, 100), "refunded")
        self.assertEqual(workflows.state(100, -1), "invalid")
        self.assertEqual(workflows.state(100, 101), "invalid")
        self.assertEqual(workflows.state(0, 0), "invalid")



    def test_match_normalization_and_split(self):
        # Format alag hai (space, lower/upper, hyphen) aur 2 rows split hain (400 + 600 = 1000)
        rows = [(" tx-01 ", 400), ("TX01", 600)]
        self.assertEqual(workflows.match("tx01", 1000, rows), "matched")
        self.assertEqual(workflows.match("tx01", 1100, rows), "short")
        self.assertEqual(workflows.match("tx01", 900, rows), "excess")
        self.assertEqual(workflows.match("other-id", 500, rows), "missing")

    def test_evaluate_summary_normal_and_boundary(self):
        import product
        # Normal case: 1 matched, 1 short
        data = {
            "events": [["A", "A-1", "1000"], ["B", "B-1", "500"]],
            "settled": [["S-1", "A", "1000"], ["S-2", "B", "400"]],
            "refunds": [["A", "1000", "0"]],
        }
        tables = product.evaluate(data)
        self.assertEqual(tables[0][0], "Summary")
        self.assertEqual(tables[0][2], [(2, 1, 1, 1500, 1400, 100)])

        # Boundary case: missing settlement (0 settled)
        data_missing = {
            "events": [["C", "C-1", "750"]],
            "settled": [["S-3", "OTHER", "750"]],
            "refunds": [["C", "750", "750"]],
        }
        tables_missing = product.evaluate(data_missing)
        self.assertEqual(tables_missing[0][2], [(1, 0, 1, 750, 0, 750)])
        