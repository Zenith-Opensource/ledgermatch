
import unittest
import workflows


class WorkflowRegressionTests(unittest.TestCase):

    def test_net_counts_duplicate_event_only_once(self):
        events = [
            ('A-01', 1000),
            ('A-01', 1000),
            ('B-01', 500)
        ]
        self.assertEqual(workflows.net(events), 1500)

    def test_state_checks_refund_boundaries(self):
        self.assertEqual(workflows.state(100, 0), 'captured')
        self.assertEqual(workflows.state(100, 40), 'partial')
        self.assertEqual(workflows.state(100, 100), 'refunded')
        self.assertEqual(workflows.state(100, 101), 'invalid')
        self.assertEqual(workflows.state(100, -1), 'invalid')

    def test_match_normalizes_and_sums_rows(self):
        rows = [
            ('TX-01', 400),
            ('tx01', 600)
        ]
        self.assertEqual(workflows.match(' tx-01 ', 1000, rows), 'matched')

    def test_match_zero_value_row_is_not_missing(self):
        self.assertEqual(workflows.match('tx-3', 0, [('TX3', 0)]), 'matched')


if __name__ == '__main__':
    unittest.main()
