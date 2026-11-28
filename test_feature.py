
import unittest
import product


class FollowUpNoteTests(unittest.TestCase):

    def setUp(self):
        self.data = {
            'events': [
                ['A', 'A-01', '1000'],
                ['B', 'B-01', '1000']
            ],
            'settled': [
                ['S-01', 'A', '500'],
                ['S-02', 'A', '500'],
                ['S-03', 'B', '900']
            ],
            'refunds': [
                ['A', '1000', '0'],
                ['B', '1000', '200']
            ],
            'notes': [
                ['B', 'Contact provider']
            ]
        }

    def test_note_appears_in_all_payments(self):
        result = product.evaluate(self.data)
        all_payments = result[1][2]
        self.assertEqual(all_payments[1][5], 'Contact provider')

    def test_duplicate_notes_are_rejected(self):
        self.data['notes'].append(['B', 'Second note'])
        with self.assertRaisesRegex(ValueError, 'Only one follow-up note'):
            product.evaluate(self.data)

    def test_unknown_payment_is_rejected(self):
        self.data['notes'] = [['X', 'Unknown payment']]
        with self.assertRaisesRegex(ValueError, 'unknown payment'):
            product.evaluate(self.data)


if __name__ == '__main__':
    unittest.main()
