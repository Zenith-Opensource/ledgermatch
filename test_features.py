"""Original feature regressions: exception triage and payment investigation."""
import csv
from html.parser import HTMLParser
from io import StringIO
import unittest

from app import render
from product import FIELDS, evaluate, explain_payment


def values(**changes):
    result = {key: example for key, _, _, example in FIELDS}
    result.update(changes)
    return result


def tables(**changes):
    data = {key: list(csv.reader(StringIO(value))) for key, value in values(**changes).items()}
    return {title: rows for title, _, rows in evaluate(data)}


class Dashboard(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = set()
        self.text = {}
        self.selected = None
        self.in_selector = False
        self.capture = None
        self.capture_tag = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get('id')
        if element_id:
            self.ids.add(element_id)
        if element_id in ('investigation-status', 'investigation-explanation'):
            self.capture = element_id
            self.capture_tag = tag
            self.text[element_id] = ''
        if tag == 'select' and element_id == 'payment':
            self.in_selector = True
        if tag == 'option' and self.in_selector and 'selected' in attrs:
            self.selected = attrs['value']

    def handle_data(self, data):
        if self.capture:
            self.text[self.capture] += data

    def handle_endtag(self, tag):
        if tag == self.capture_tag:
            self.capture = None
            self.capture_tag = None
        if tag == 'select':
            self.in_selector = False


class ExceptionTriageTests(unittest.TestCase):
    def test_largest_discrepancies_first_without_changing_all_payments(self):
        result = tables(events='A,A-01,1000\nB,B-01,1000\nC,C-01,1000\nD,D-01,700',
                        settled='S-01,A,500\nS-02,A,500\nS-03,B,900\nS-04,C,1300')
        self.assertEqual(result['Follow-up exceptions'],
                         [('D', 700, 0, 700, 'missing'),
                          ('C', 1000, 1300, -300, 'excess payout'),
                          ('B', 1000, 900, 100, 'short')])
        self.assertEqual([row[0] for row in result['All payments']], ['A', 'B', 'C', 'D'])

    def test_equal_discrepancies_keep_original_order(self):
        result = tables(events='B,B-01,1000\nC,C-01,1000\nD,D-01,300',
                        settled='S-01,B,700\nS-02,C,1300')
        self.assertEqual([row[0] for row in result['Follow-up exceptions']], ['B', 'C', 'D'])
        self.assertEqual([row[3] for row in result['Follow-up exceptions']], [300, -300, 300])

    def test_missing_zero_expected_is_still_an_exception(self):
        result = tables(events='E,E-01,0\nB,B-01,1000', settled='S-01,B,950')
        self.assertEqual(result['Follow-up exceptions'],
                         [('B', 1000, 950, 50, 'short'), ('E', 0, 0, 0, 'missing')])

    def test_all_matched_needs_no_triage(self):
        self.assertEqual(tables(settled='S-01,A,1000\nS-02,B,1000')['Follow-up exceptions'], [])


class PaymentInvestigationTests(unittest.TestCase):
    def test_explanations_cover_each_status_and_signed_amount(self):
        cases = [
            (('A', 1000, 1000, 0, 'matched'), 'The settlement total matches the expected amount.'),
            (('B', 1000, 900, 100, 'short'), 'The payout is short by 100 paise.'),
            (('C', 1000, 1300, -300, 'excess payout'),
             'The payout exceeds the expected amount by 300 paise.'),
            (('D', 700, 0, 700, 'missing'), 'No matching settlement record was found.'),
            (('E', 0, 0, 0, 'missing'), 'No matching settlement record was found.'),
        ]
        for row, reason in cases:
            with self.subTest(status=row[-1], expected=row[1]):
                explanation = explain_payment(row)
                self.assertEqual(explanation, f'Payment {row[0]}: expected {row[1]} paise, '
                                 f'settled {row[2]} paise, difference {row[3]} paise. {reason}')

    def test_selection_shows_requested_payment(self):
        dashboard = Dashboard(render(values(payment='B')))
        self.assertIn('investigation', dashboard.ids)
        self.assertEqual(dashboard.selected, 'B')
        self.assertIn('short', dashboard.text['investigation-status'])
        self.assertEqual(dashboard.text['investigation-explanation'],
                         explain_payment(('B', 1000, 900, 100, 'short')))

    def test_unknown_selection_falls_back_to_first_payment(self):
        for selection in ('unknown', ''):
            with self.subTest(selection=selection):
                dashboard = Dashboard(render(values(payment=selection)))
                self.assertEqual(dashboard.selected, 'A')
                self.assertIn('matched', dashboard.text['investigation-status'])
                self.assertEqual(dashboard.text['investigation-explanation'],
                                 explain_payment(('A', 1000, 1000, 0, 'matched')))

    def test_missing_zero_expected_has_missing_explanation(self):
        dashboard = Dashboard(render(values(events='A,A-01,1000\nE,E-01,0',
                                            settled='S-01,A,1000', payment='E')))
        self.assertEqual(dashboard.selected, 'E')
        self.assertIn('missing', dashboard.text['investigation-status'])
        self.assertEqual(dashboard.text['investigation-explanation'],
                         explain_payment(('E', 0, 0, 0, 'missing')))

    def test_dashboard_escapes_payment_reference(self):
        reference = '<script>alert(1)</script>'
        html = render(values(events=f'{reference},E-01,1000',
                             settled=f'S-01,{reference},1000',
                             refunds=f'{reference},1000,0', payment=reference.upper()))
        self.assertNotIn('<script>', html.lower())
        dashboard = Dashboard(html)
        self.assertEqual(dashboard.selected, reference.upper())
        self.assertIn(reference.upper(), dashboard.text['investigation-explanation'])

    def test_invalid_input_does_not_show_stale_investigation(self):
        html = render(values(settled='', payment='B'))
        self.assertIn('role="alert"', html)
        self.assertNotIn('investigation', Dashboard(html).ids)


if __name__ == '__main__':
    unittest.main()
