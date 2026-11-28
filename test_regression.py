import unittest
import workflows


class RegressionTests(unittest.TestCase):

    def test_net_different_ids_same_amount(self):
        self.assertEqual(
            workflows.net([("A", 500), ("B", 500)]),
            1000
        )

    def test_state_refund_greater_than_capture(self):
        self.assertEqual(
            workflows.state(500, 600),
            "invalid"
        )

    def test_match_both_amounts_zero(self):
        self.assertEqual(
            workflows.match("tx-3", 0, [("TX3", 0)]),
            "matched"
        )


if __name__ == "__main__":
    unittest.main()