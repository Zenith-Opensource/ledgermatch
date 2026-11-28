import unittest

from workflows import match, net, state


class WorkflowRegressionTests(unittest.TestCase):
    def test_net_counts_distinct_equal_refunds_and_skips_a_retry(self):
        events = [("sale", 100), ("r1", -15), ("r2", -15), ("r1", -15)]

        self.assertEqual(net(events), 70)

    def test_net_empty_returns_zero(self):
        self.assertEqual(net([]), 0)

    def test_refund_boundaries(self):
        cases = [
            (-1, "invalid"),
            (0, "captured"),
            (1, "partial"),
            (2, "refunded"),
            (3, "invalid"),
        ]
        for refund, expected in cases:
            with self.subTest(refund=refund):
                self.assertEqual(state(2, refund), expected)

    def test_capture_keyword_is_supported(self):
        self.assertEqual(state(capture=5, refund=5), "refunded")

    def test_match_counts_equal_rows_across_reference_formats(self):
        rows = [(" P7 ", 50), ("p-7", 50), ("other", 900)]

        self.assertEqual(match(" - p-7 - ", 100, rows), "matched")

    def test_match_exact_row_plus_extra_is_excess(self):
        self.assertEqual(match("x", 100, [("x", 100), ("X", 1)]), "excess")

    def test_match_zero_row_and_missing_are_different(self):
        self.assertEqual(match("tx-3", 0, [("TX3", 0)]), "matched")
        self.assertEqual(match("tx-3", 0, [("other", 0)]), "missing")
        self.assertEqual(match("tx-3", 0, []), "missing")

    def test_match_preserves_inner_spaces(self):
        self.assertEqual(match("A B", 100, [("AB", 100)]), "missing")
