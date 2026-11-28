import unittest

from workflows import match, net, state


class WorkflowRegressionTests(unittest.TestCase):
    def test_net_ignores_duplicate_event(self):
        self.assertEqual(
            net([('capture-1', 1000), ('capture-1', 1000), ('refund-1', -200)]),
            800,
        )

    def test_net_keeps_distinct_events_with_same_amount(self):
        self.assertEqual(net([('capture-1', 1000), ('capture-2', 1000)]), 2000)

    def test_refund_states_and_boundaries(self):
        self.assertEqual(state(1000, 0), 'captured')
        self.assertEqual(state(1000, 1), 'partial')
        self.assertEqual(state(1000, 1000), 'refunded')
        self.assertEqual(state(1000, -1), 'invalid')
        self.assertEqual(state(1000, 1001), 'invalid')
        self.assertEqual(state(0, 0), 'invalid')

    def test_match_normalizes_reference_and_sums_rows(self):
        rows = [('a-01', 400), (' A01 ', 600)]
        self.assertEqual(match('A-01', 1000, rows), 'matched')

    def test_match_reports_missing_short_and_excess(self):
        self.assertEqual(match('X-9', 500, [('X9', 400)]), 'short')
        self.assertEqual(match('X-9', 500, [('X9', 600)]), 'excess')
        self.assertEqual(match('Y-2', 500, [('X9', 500)]), 'missing')


if __name__ == '__main__':
    unittest.main()