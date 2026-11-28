import unittest

from app import format_rupees, render
from product import summarize
from workflows import match, net, state


class RegressionTests(unittest.TestCase):
    def test_net_skips_duplicate_and_empty(self):
        self.assertEqual(net([]), 0)
        self.assertEqual(net([('E1', 1000), ('E1', 1000), ('E2', -250)]), 750)

    def test_state_boundaries(self):
        self.assertEqual(state(1000, 0), 'captured')
        self.assertEqual(state(1000, 400), 'partial')
        self.assertEqual(state(1000, 1000), 'refunded')
        self.assertEqual(state(1000, -1), 'invalid')
        self.assertEqual(state(1000, 1001), 'invalid')

    def test_match_normalization_and_totals(self):
        rows = [(' ref-1 ', 400), ('REF1', 600)]
        self.assertEqual(match('ref-1', 1000, rows), 'matched')
        self.assertEqual(match('ref-1', 1200, rows), 'short')
        self.assertEqual(match('ref-1', 900, rows), 'excess')
        self.assertEqual(match('ref-2', 500, rows), 'missing')
        self.assertEqual(match('ref-1', 100, [('ref-1', 0)]), 'short')

    def test_summarize_normal_with_duplicates_and_exception(self):
        data = {
            'events': [['A', 'A-01', '1000'], ['A', 'A-01', '1000'], ['B', 'B-01', '1000']],
            'settled': [['S-01', 'A', '500'], ['S-02', 'A', '500'], ['S-03', 'B', '900']],
        }
        result = summarize(data)
        self.assertEqual(result['total_expected'], 2000)
        self.assertEqual(result['total_settled'], 1900)
        self.assertEqual(result['net_difference'], 100)
        self.assertEqual(result['exceptions'], 1)
        self.assertEqual(result['duplicates'], 1)

    def test_summarize_all_matched_zero_exceptions(self):
        data = {
            'events': [['A', 'A-01', '1500']],
            'settled': [['S-01', 'a', '1500']],
        }
        result = summarize(data)
        self.assertEqual(result['total_expected'], 1500)
        self.assertEqual(result['total_settled'], 1500)
        self.assertEqual(result['net_difference'], 0)
        self.assertEqual(result['exceptions'], 0)
        self.assertEqual(result['duplicates'], 0)

    def test_summarize_includes_unlinked_settlement_in_total(self):
        data = {
            'events': [['A', 'A-01', '1000']],
            'settled': [['S-01', 'A', '1000'], ['S-02', 'Z', '500']],
        }
        result = summarize(data)
        self.assertEqual(result['total_expected'], 1000)
        self.assertEqual(result['total_settled'], 1500)
        self.assertEqual(result['net_difference'], -500)

    def test_format_rupees_and_render_kpi_bar(self):
        self.assertEqual(format_rupees(2000), 'Rs. 20.00')
        self.assertEqual(format_rupees(-150), '-Rs. 1.50')
        html = render({})
        self.assertIn('Ledger Summary', html)
        self.assertIn('Total Expected', html)
        self.assertIn('2000 p', html)
        self.assertIn('Duplicates Skipped', html)
        self.assertIn('ring-chart', html)
        self.assertIn('conic-gradient', html)
        self.assertIn('filter-btn', html)

    def test_status_filter_and_counts(self):
        data = {
            'events': [['A', 'A-01', '1000'], ['B', 'B-01', '1000']],
            'settled': [['S-01', 'A', '1000'], ['S-02', 'B', '900']],
        }
        summary = summarize(data)
        self.assertEqual(summary['status_counts'], {'matched': 1, 'short': 1, 'excess': 0, 'missing': 0})
        self.assertEqual(summary['total_payments'], 2)
        self.assertEqual(summary['settled_pct'], 95)

        filtered = render({'status': 'short'})
        all_section = filtered.split('<h2>All payments</h2>')[1].split('<h2>Refund review</h2>')[0]
        self.assertIn('<td>B</td>', all_section)
        self.assertNotIn('<td>A</td>', all_section)


if __name__ == '__main__':
    unittest.main()
