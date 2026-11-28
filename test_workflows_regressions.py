import unittest
from workflows import net, state, match


class RegressionTests(unittest.TestCase):

    def test_duplicate_events(self):
        events = [
            ("A", 500),
            ("B", 500),
            ("A", 500)
        ]
        self.assertEqual(net(events), 1000)

    def test_duplicate_refunds(self):
        events = [
            ("A", 1000),
            ("R1", -100),
            ("R2", -100),
            ("R1", -100)
        ]
        self.assertEqual(net(events), 800)

    def test_empty_events(self):
        self.assertEqual(net([]), 0)

    def test_refund_boundaries(self):
        self.assertEqual(state(1000, -1), "invalid")
        self.assertEqual(state(1000, 0), "captured")
        self.assertEqual(state(1000, 999), "partial")
        self.assertEqual(state(1000, 1000), "refunded")
        self.assertEqual(state(1000, 1001), "invalid")

    def test_normalized_settlements(self):
        rows = [(" a- ", 500), ("A", 500)]
        self.assertEqual(match("A", 1000, rows), "matched")

    def test_zero_settlement(self):
        self.assertEqual(
            match("A", 0, [("A", 0)]), "matched"
        )

    def test_missing_settlement(self):
        self.assertEqual(match("A", 0, []), "missing")

    def test_excess_settlement(self):
        rows = [("A", 1000), ("A", 100)]
        self.assertEqual(match("A", 1000, rows), "excess")


if __name__ == "__main__":
    unittest.main()