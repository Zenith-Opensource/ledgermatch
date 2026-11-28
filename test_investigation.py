"""Regression test suite for the Visual Investigation Studio in LedgerMatch."""

import unittest
from product import investigate, render_investigation_studio


class InvestigationStudioTests(unittest.TestCase):
    def test_matched_payment(self):
        """1. Matched payment: expected net equals settled across distinct lines."""
        data = {
            'events': [['A', 'A-01', '1000']],
            'settled': [['S-01', 'A', '1000']],
            'refunds': [['A', '1000', '0']]
        }
        res = investigate(data, 'A')
        self.assertTrue(res['found'])
        self.assertEqual(res['status'], 'matched')
        self.assertEqual(res['summary']['expected'], 1000)
        self.assertEqual(res['summary']['settled'], 1000)
        self.assertEqual(res['summary']['difference'], 0)
        self.assertIn('fully reconciled', res['explanation'])

    def test_short_settlement(self):
        """2. Short settlement: settled total is less than expected net amount."""
        data = {
            'events': [['B', 'B-01', '1000']],
            'settled': [['S-02', 'B', '900']],
            'refunds': [['B', '1000', '0']]
        }
        res = investigate(data, 'B')
        self.assertTrue(res['found'])
        self.assertEqual(res['status'], 'short')
        self.assertEqual(res['summary']['expected'], 1000)
        self.assertEqual(res['summary']['settled'], 900)
        self.assertEqual(res['summary']['difference'], 100)
        self.assertIn('under-settled', res['explanation'])
        self.assertIn('100 paise', res['explanation'])

    def test_excess_settlement(self):
        """3. Excess settlement: settled total exceeds expected net amount."""
        data = {
            'events': [['C', 'C-01', '1000']],
            'settled': [['S-03', 'C', '1250']],
            'refunds': [['C', '1000', '0']]
        }
        res = investigate(data, 'C')
        self.assertTrue(res['found'])
        self.assertEqual(res['status'], 'excess')
        self.assertEqual(res['summary']['expected'], 1000)
        self.assertEqual(res['summary']['settled'], 1250)
        self.assertEqual(res['summary']['difference'], -250)
        self.assertIn('excess settlement', res['explanation'])

    def test_missing_settlement(self):
        """4. Missing settlement: zero settlement rows match the reference."""
        data = {
            'events': [['D', 'D-01', '1000']],
            'settled': [['S-04', 'OTHER', '1000']],
            'refunds': [['D', '1000', '0']]
        }
        res = investigate(data, 'D')
        self.assertTrue(res['found'])
        self.assertEqual(res['status'], 'missing')
        self.assertEqual(res['summary']['expected'], 1000)
        self.assertEqual(res['summary']['settled'], 0)
        self.assertEqual(res['summary']['difference'], 1000)
        self.assertIn('missing settlement', res['explanation'])

    def test_duplicate_event_ids(self):
        """5. Duplicate event IDs: repeated events are deduplicated in expected net and marked in sequence."""
        data = {
            'events': [
                ['E', 'E-01', '1000'],
                ['E', 'E-01', '1000'],   # Duplicate capture
                ['E', 'E-02', '-200'],
                ['E', 'E-02', '-200'],   # Duplicate refund
            ],
            'settled': [['S-05', 'E', '800']],
            'refunds': [['E', '1000', '200']]
        }
        res = investigate(data, 'E')
        self.assertTrue(res['found'])
        self.assertEqual(res['summary']['captured'], 1000)
        self.assertEqual(res['summary']['refunds'], 200)
        self.assertEqual(res['summary']['expected'], 800)
        self.assertEqual(res['summary']['settled'], 800)
        self.assertEqual(res['status'], 'matched')

        # Verify duplicate events in sequence
        dup_events = [e for e in res['sequence'] if e['type'] == 'duplicate_ignored']
        self.assertEqual(len(dup_events), 2)
        self.assertEqual(dup_events[0]['id'], 'E-01')
        self.assertEqual(dup_events[1]['id'], 'E-02')

    def test_two_distinct_settlement_rows_identical_amounts(self):
        """6. Two distinct settlement rows with identical amounts must both be counted."""
        data = {
            'events': [['F', 'F-01', '1000']],
            'settled': [
                ['S-06', 'F', '500'],
                ['S-07', 'F', '500'],  # Equal amount, distinct line ID
            ],
            'refunds': [['F', '1000', '0']]
        }
        res = investigate(data, 'F')
        self.assertTrue(res['found'])
        self.assertEqual(res['summary']['settled'], 1000)
        self.assertEqual(res['status'], 'matched')
        settlement_entries = [e for e in res['sequence'] if e['type'] == 'settlement']
        self.assertEqual(len(settlement_entries), 2)

    def test_empty_data(self):
        """7. Empty data: handles missing or empty events gracefully without crashing."""
        res = investigate({}, 'A')
        self.assertFalse(res['found'])
        self.assertEqual(res['status'], 'empty')
        self.assertEqual(res['summary']['expected'], 0)
        self.assertEqual(res['sequence'], [])

        res_none = investigate({'events': []}, None)
        self.assertFalse(res_none['found'])

    def test_unknown_payment_reference(self):
        """8. Unknown payment reference: reference not in notifications is reported cleanly."""
        data = {
            'events': [['A', 'A-01', '1000']],
            'settled': [['S-01', 'A', '1000']],
            'refunds': [['A', '1000', '0']]
        }
        res = investigate(data, 'NONEXISTENT')
        self.assertFalse(res['found'])
        self.assertEqual(res['status'], 'unknown_reference')
        self.assertIn('NONEXISTENT', res['explanation'])
        self.assertIn('A', res['available_refs'])

    def test_zero_value_settlement_vs_missing(self):
        """Zero-value settlement row vs completely missing settlement line."""
        # Row exists with 0 settled paise -> settled is 0, but status is short (not missing)
        data_zero = {
            'events': [['G', 'G-01', '1000']],
            'settled': [['S-08', 'G', '0']],
            'refunds': [['G', '1000', '0']]
        }
        res_zero = investigate(data_zero, 'G')
        self.assertEqual(res_zero['status'], 'short')
        self.assertEqual(res_zero['summary']['settled'], 0)

        # No row exists at all -> status is missing
        data_missing = {
            'events': [['G', 'G-01', '1000']],
            'settled': [],
            'refunds': [['G', '1000', '0']]
        }
        res_missing = investigate(data_missing, 'G')
        self.assertEqual(res_missing['status'], 'missing')

    def test_reference_normalization(self):
        """Reference normalization ignores outer whitespace, hyphens, and letter case."""
        data = {
            'events': [[' pay-test ', 'PT-01', '1000']],
            'settled': [['S-09', 'PAYTEST', '1000']],
            'refunds': [['paytest', '1000', '0']]
        }
        # Investigate using another variant of the reference
        res = investigate(data, 'P-A-Y-TEST')
        self.assertTrue(res['found'])
        self.assertEqual(res['target_ref'], 'PAYTEST')
        self.assertEqual(res['status'], 'matched')

    def test_render_investigation_studio_html(self):
        """HTML renderer produces valid markup containing summary, sequence, and select."""
        data = {
            'events': [['A', 'A-01', '1000'], ['B', 'B-01', '1000']],
            'settled': [['S-01', 'A', '1000'], ['S-02', 'B', '900']],
            'refunds': [['A', '1000', '0'], ['B', '1000', '0']]
        }
        html = render_investigation_studio(data, 'B')
        self.assertIn('Visual Investigation Studio', html)
        self.assertIn('Payment B', html)
        self.assertIn('Expected Net', html)
        self.assertIn('Chronological Event Sequence', html)
        self.assertIn('Deterministic Analysis', html)


if __name__ == '__main__':
    unittest.main()
