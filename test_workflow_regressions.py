
import unittest
import workflows
import product

class WorkflowRegressionTests(unittest.TestCase):

    def test_net_ignores_duplicate_event(self):
        events = [
            ("payment-1", 1000),
            ("payment-1", 1000),
            ("refund-1", -250)
        ]

        self.assertEqual(workflows.net(events), 750)

    def test_state_full_refund_boundary(self):
        self.assertEqual(workflows.state(1000, 1000), "refunded")

    def test_match_normalizes_and_sums_references(self):
        rows = [
            ("pay-42", 400),
            (" PAY42 ", 600),
            ("OTHER-1", 900)
        ]

        self.assertEqual(
            workflows.match("PAY-42", 1000, rows),
            "matched"
        )


class ProductFollowUpNoteTests(unittest.TestCase):

    def setUp(self):
        self.data = {
            'events': [
                ['A', 'A-01', '1000'],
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
                ['B', 'Contact the gateway']
            ]
        }

    def test_note_attached_to_correct_payment(self):
        tables = product.evaluate(self.data)

        exceptions = tables[0][2]

        self.assertEqual(
            exceptions[0][-1],
            'Contact the gateway'
        )

    def test_empty_notes_are_allowed(self):
        self.data['notes'] = []

        tables = product.evaluate(self.data)

        all_payments = tables[1][2]

        self.assertEqual(len(all_payments), 2)
        self.assertEqual(all_payments[1][-1], '')

    def test_unknown_payment_reference_is_rejected(self):
        self.data['notes'] = [['Z', 'Unknown payment']]

        with self.assertRaises(ValueError):
            product.evaluate(self.data)

    def test_duplicate_notes_are_rejected(self):
        self.data['notes'] = [
            ['B', 'First note'],
            ['B', 'Second note']
        ]

        with self.assertRaises(ValueError):
            product.evaluate(self.data)