"""Additional regression tests for LedgerMatch fixes and feature helpers."""
import unittest
import workflows
import app

class RegressionTests(unittest.TestCase):
    def test_net_deduplicates_event_ids_but_not_distinct_ids(self):
        self.assertEqual(workflows.net([("a", 500), ("a", 500), ("b", 500)]), 1000)

    def test_net_deduplicates_refund_event(self):
        self.assertEqual(workflows.net([("capture", 1000), ("refund", -200), ("refund", -200)]), 800)

    def test_state_boundaries(self):
        self.assertEqual(workflows.state(1000, 0), "captured")
        self.assertEqual(workflows.state(1000, 1), "partial")
        self.assertEqual(workflows.state(1000, 1000), "refunded")
        self.assertEqual(workflows.state(1000, -1), "invalid")
        self.assertEqual(workflows.state(1000, 1001), "invalid")
        self.assertEqual(workflows.state(0, 0), "invalid")

    def test_match_normalizes_and_aggregates(self):
        self.assertEqual(workflows.match("pay-49", 1833, [(" PAY49 ", 1783), ("Pay-49", 50)]), "matched")

    def test_match_missing_is_distinct_from_present_zero(self):
        self.assertEqual(workflows.match("TX3", 0, []), "missing")
        self.assertEqual(workflows.match("TX3", 0, [("tx-3", 0)]), "matched")

    def test_match_short_and_excess(self):
        self.assertEqual(workflows.match("x-1", 100, [("X1", 90)]), "short")
        self.assertEqual(workflows.match("x-1", 100, [("X1", 110)]), "excess")

    def test_browser_allows_blank_optional_notes(self):
        html = app.render({})
        self.assertNotIn('role="alert"', html)
        self.assertIn('<h2>All payments</h2>', html)

if __name__ == "__main__":
    unittest.main()
