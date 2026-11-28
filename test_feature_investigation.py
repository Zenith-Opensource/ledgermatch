import unittest

import app
import product


class SettlementEvidenceTests(unittest.TestCase):
    def data(self, settlement):
        return {'settled': settlement}

    def test_short_exception_displays_contributing_row(self):
        evidence = product.settlement_evidence(
            self.data([['S-01', 'A', '40']]), 'A'
        )
        self.assertTrue(evidence['found'])
        self.assertEqual(evidence['aggregate'], 40)
        self.assertEqual(evidence['rows'], [
            {'line_id': 'S-01', 'reference': 'A', 'amount': 40}
        ])

    def test_excess_exception_displays_all_contributing_rows(self):
        evidence = product.settlement_evidence(
            self.data([['S-01', 'pay-a', '60'], ['S-02', 'PAY-A', '50']]), ' PAY-A '
        )
        self.assertEqual(evidence['aggregate'], 110)
        self.assertEqual([row['line_id'] for row in evidence['rows']], ['S-01', 'S-02'])

    def test_missing_reference_has_no_evidence_rows(self):
        evidence = product.settlement_evidence(
            self.data([['S-01', 'OTHER', '0']]), 'MISSING'
        )
        self.assertFalse(evidence['found'])
        self.assertEqual(evidence['aggregate'], 0)
        self.assertEqual(evidence['rows'], [])

    def test_present_zero_value_row_is_not_missing(self):
        evidence = product.settlement_evidence(
            self.data([['S-01', 'pay-zero', '0']]), 'PAY-ZERO'
        )
        self.assertTrue(evidence['found'])
        self.assertEqual(evidence['aggregate'], 0)
        self.assertEqual(len(evidence['rows']), 1)

    def test_different_reference_formats_group_correctly(self):
        evidence = product.settlement_evidence(
            self.data([
                ['S-01', '  pay-a  ', '25'],
                ['S-02', 'PAY-A', '25'],
                ['S-03', 'pay-a-extra', '25'],
            ]), 'P-A-Y-A'
        )
        self.assertEqual(evidence['aggregate'], 50)
        self.assertEqual(len(evidence['rows']), 2)

    def test_equal_amount_lines_remain_separate(self):
        evidence = product.settlement_evidence(
            self.data([['S-01', 'A', '50'], ['S-02', 'A', '50']]), 'A'
        )
        self.assertEqual([row['line_id'] for row in evidence['rows']], ['S-01', 'S-02'])
        self.assertEqual(evidence['aggregate'], 100)

    def test_evidence_total_agrees_with_reconciliation_total(self):
        data = {
            'events': [['A', 'A-1', '100']],
            'settled': [['S-01', 'A', '40'], ['S-02', 'a', '60']],
            'refunds': [['A', '100', '0']],
        }
        tables = product.evaluate(data)
        balance = tables[1][2][0]
        evidence = product.settlement_evidence(data, balance[0])
        self.assertEqual(evidence['aggregate'], balance[2])
        self.assertEqual(evidence['aggregate'], 100)

    def test_dynamic_html_values_are_escaped(self):
        html = app.render({
            'events': 'A,A-1,100',
            'settled': 'S-01,A,40\nS-02,A,60',
            'refunds': 'A,100,0',
        })
        self.assertIn('Exception investigation', html)
        self.assertIn('S-01', html)

        html = app.render({
            'events': '<b>A</b>,A-1,100',
            'settled': 'S-<i>,<b>A</b>,40',
            'refunds': '<b>A</b>,100,0',
        })
        self.assertIn('&lt;b&gt;A&lt;/b&gt;', html)
        self.assertNotIn('<b>A</b>', html)

    def test_matched_payments_remain_in_complete_results(self):
        html = app.render({
            'events': 'A,A-1,100',
            'settled': 'S-01,A,100',
            'refunds': 'A,100,0',
        })
        self.assertIn('All payments', html)
        self.assertIn('<td>A</td>', html)
        self.assertIn('No payment exceptions need investigation.', html)


if __name__ == '__main__':
    unittest.main()
