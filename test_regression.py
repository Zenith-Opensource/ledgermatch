import unittest
import workflows
from product import evaluate


class RegressionTests(unittest.TestCase):

    def test_duplicate_event_is_counted_once(self):
        events = [
            ("A-01", 1000),
            ("A-01", 1000),
            ("B-01", 500),
        ]

        self.assertEqual(workflows.net(events), 1500)

    def test_negative_refund_is_invalid(self):
        self.assertEqual(workflows.state(1000, -50), "invalid")

    def test_refund_greater_than_capture_is_invalid(self):
        self.assertEqual(workflows.state(1000, 1200), "invalid")

    def test_normalized_settlement_reference(self):
        rows = [
            ("pay-49", 40),
            ("PAY49", 60),
        ]

        self.assertEqual(
            workflows.match(" Pay-49 ", 100, rows),
            "matched",
        )

    def test_reviewer_summary_counts_followups(self):
        data = {
            "events": [
                ["A", "A-01", "1000"],
                ["A", "A-01", "1000"],
                ["B", "B-01", "1000"],
            ],
            "settled": [
                ["S-01", "A", "500"],
                ["S-02", "A", "500"],
                ["S-03", "B", "900"],
            ],
            "refunds": [
                ["A", "1000", "0"],
                ["B", "1000", "200"],
            ],
        }

        tables = evaluate(data)

        summary = tables[0][2]

        self.assertEqual(summary[0], ("Payments reviewed", 2))
        self.assertEqual(summary[1], ("Matched", 1))
        self.assertEqual(summary[2], ("Follow-up required", 1))
        self.assertEqual(summary[3], ("Outstanding amount (paise)", 100))


if __name__ == "__main__":
    unittest.main()