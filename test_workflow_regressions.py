
import unittest
import workflows


class WorkflowRegressionTests(unittest.TestCase):

    def test_net_ignores_duplicate_event(self):
        events = [
            ("payment-1", 1000),
            ("payment-1", 1000),
            ("refund-1", -250)
        ]

        self.assertEqual(workflows.net(events), 750)

    def test_state_full_refund_boundary(self):
        self.assertEqual(workflows.state(1000, 1000), "refunded")

    def test_match_normalizes_and_sums_references(self):
        rows = [
            ("pay-42", 400),
            (" PAY42 ", 600),
            ("OTHER-1", 900)
        ]

        self.assertEqual(
            workflows.match("PAY-42", 1000, rows),
            "matched"
        )


if __name__ == "__main__":
    unittest.main()
