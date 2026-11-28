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