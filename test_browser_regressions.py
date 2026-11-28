"""Existing product, HTML-rendering and local HTTP behavior; no feature tests."""
import csv
from html.parser import HTMLParser
from http.client import HTTPConnection
from http.server import HTTPServer
from io import StringIO
from threading import Thread
from urllib.parse import urlencode
import unittest

from app import Handler, render
from product import FIELDS, evaluate


def example_values(**changes):
    values = {key: example for key, _, _, example in FIELDS}
    values.update(changes)
    return values


def product_tables(**changes):
    values = example_values(**changes)
    data = {key: list(csv.reader(StringIO(value))) for key, value in values.items()}
    return {title: rows for title, _, rows in evaluate(data)}


class RenderedTables(HTMLParser):
    """Read table cells so assertions cannot accidentally match textarea values."""

    def __init__(self, html):
        super().__init__()
        self.tables = []
        self.row = None
        self.cell = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.tables.append([])
        elif tag == 'tr':
            self.row = []
        elif tag == 'td':
            self.cell = ''

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data

    def handle_endtag(self, tag):
        if tag == 'td':
            self.row.append(self.cell)
            self.cell = None
        elif tag == 'tr':
            if self.row:
                self.tables[-1].append(self.row)
            self.row = None


class BrowserRegressionTests(unittest.TestCase):
    def test_default_example_and_normalized_references(self):
        expected = [('A', 1000, 1000, 0, 'matched'), ('B', 1000, 900, 100, 'short')]
        for changes in ({}, {'events': ' a- ,A-01,1000\nA,A-01,1000\nb-,B-01,1000',
                             'settled': 'S-01,a-,500\nS-02,A,500\nS-03, B- ,900'}):
            with self.subTest(changes=changes):
                tables = product_tables(**changes)
                self.assertEqual(tables['All payments'], expected)
                self.assertEqual(tables['Follow-up exceptions'], [expected[1]])
                self.assertEqual(tables['Refund review'], [('A', 'captured'), ('B', 'partial')])
                rendered = RenderedTables(render(example_values(**changes))).tables
                self.assertEqual(rendered[1], [[str(value) for value in row] for row in expected])

    def test_settlement_boundaries_and_excess_payout_presentation(self):
        for amount, status, difference in ((1000, 'matched', 0), (900, 'short', 100),
                                           (1100, 'excess payout', -100), (0, 'short', 1000)):
            with self.subTest(amount=amount):
                values = example_values(settled=f'S-01,A,1000\nS-02,B,{amount}')
                expected = ('B', 1000, amount, difference, status)
                tables = product_tables(settled=values['settled'])
                self.assertEqual(tables['All payments'][1], expected)
                self.assertEqual(tables['Follow-up exceptions'], [] if status == 'matched' else [expected])
                self.assertEqual(RenderedTables(render(values)).tables[1][1], [str(v) for v in expected])
        tables = product_tables(settled='S-01,A,1000')
        self.assertEqual(tables['Follow-up exceptions'], [('B', 1000, 0, 1000, 'missing')])
        for settled, status in (('S-01,A,1000', 'missing'),
                                ('S-01,A,1000\nS-02,E,0', 'matched')):
            with self.subTest(zero_expected_status=status):
                tables = product_tables(events='A,A-01,1000\nE,E-01,0', settled=settled)
                self.assertEqual(tables['All payments'][1], ('E', 0, 0, 0, status))

    def test_all_matched_has_no_follow_up_rows(self):
        values = example_values(settled='S-01,A,1000\nS-02,B,1000')
        self.assertEqual(product_tables(settled=values['settled'])['Follow-up exceptions'], [])
        html = render(values)
        self.assertEqual(RenderedTables(html).tables[0], [])
        self.assertIn('No items to show.', html)
        self.assertNotIn('role="alert"', html)

    def test_existing_payment_order_is_preserved(self):
        tables = product_tables(events='B,B-01,1000\nC,C-01,1000\nA,A-01,1000',
                                settled='S-01,A,1000\nS-02,B,900\nS-03,C,300')
        self.assertEqual([row[0] for row in tables['All payments']], ['B', 'C', 'A'])
        self.assertEqual([row[0] for row in tables['Follow-up exceptions']], ['B', 'C'])

    def test_refund_boundaries_reach_rendered_review(self):
        values = example_values(refunds='A,1000,-1\nB,1000,0\nC,1000,999\nD,1000,1000\nE,1000,1001')
        expected = [('A', 'invalid'), ('B', 'captured'), ('C', 'partial'),
                    ('D', 'refunded'), ('E', 'invalid')]
        self.assertEqual(product_tables(refunds=values['refunds'])['Refund review'], expected)
        self.assertEqual(RenderedTables(render(values)).tables[2], [list(row) for row in expected])

    def test_actual_input_validation_returns_helpful_alerts(self):
        cases = [
            ({'settled': ''}, 'Settlement lines: enter 1 to 200 complete rows.'),
            ({'events': 'A,,1000'}, 'Payment notifications: enter 1 to 200 complete rows.'),
            ({'events': 'A,A-01'}, 'Payment notifications, row 1: wrong number of columns'),
            ({'events': 'A,A-01,1.5'}, 'Payment notifications, row 1:'),
            ({'events': '"A,A-01,1000'}, 'unexpected end of data'),
            ({'settled': 'S-01,A,500\nS-01,A,500'}, 'Settlement line IDs must be unique'),
            ({'refunds': 'A,0,0'}, 'Refund review: capture must be positive'),
            ({'refunds': 'A,-1,0'}, 'expected a non-negative whole number'),
            ({'events': '\n'.join(f'A,E-{i},1' for i in range(201))},
             'Payment notifications: enter 1 to 200 complete rows.'),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes):
                html = render(example_values(**changes))
                self.assertIn('role="alert"', html)
                self.assertIn('Check your input', html)
                self.assertIn(message, html)
                self.assertEqual(RenderedTables(html).tables, [])
        at_limit = render(example_values(events='\n'.join(f'A,E-{i},1' for i in range(200))))
        self.assertNotIn('role="alert"', at_limit)
        self.assertEqual(RenderedTables(at_limit).tables[1][0][1], '200')

    def test_html_escapes_form_values_and_result_cells(self):
        reference = '<script>alert(1)</script>'
        values = example_values(events=f'{reference},E-01,1000', settled=f'S-01,{reference},1000',
                                refunds=f'{reference},1000,0')
        html = render(values)
        self.assertNotIn('<script>', html.lower())
        self.assertIn('&lt;script&gt;', html)
        self.assertEqual(RenderedTables(html).tables[1][0][0], reference.upper())
        self.assertEqual(RenderedTables(html).tables[2][0][0], reference)
        invalid = render(example_values(events='</textarea><script>alert(1)</script>'))
        self.assertNotIn('<script>', invalid)
        self.assertIn('&lt;/textarea&gt;&lt;script&gt;', invalid)
        self.assertIn('role="alert"', invalid)


class QuietHandler(Handler):
    def log_message(self, format, *args):
        pass


class HTTPRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(('127.0.0.1', 0), QuietHandler)
        cls.thread = Thread(target=cls.server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=3)
        cls.server.server_close()

    def request(self, method, path='/', body=None, headers=None):
        connection = HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_get_serves_example_and_stylesheet(self):
        status, headers, body = self.request('GET')
        self.assertEqual(status, 200)
        self.assertEqual(headers['Content-Type'], 'text/html; charset=utf-8')
        self.assertEqual(int(headers['Content-Length']), len(body))
        self.assertEqual(RenderedTables(body.decode()).tables[1][1], ['B', '1000', '900', '100', 'short'])
        status, headers, body = self.request('GET', '/style.css')
        self.assertEqual(status, 200)
        self.assertEqual(headers['Content-Type'], 'text/css')
        self.assertGreater(len(body), 0)

    def test_post_reconciles_and_preserves_blank_validation(self):
        body = urlencode(example_values(settled='S-01,A,1000\nS-02,B,1100'))
        status, _, response = self.request('POST', body=body,
                                           headers={'Content-Type': 'application/x-www-form-urlencoded'})
        self.assertEqual(status, 200)
        self.assertEqual(RenderedTables(response.decode()).tables[0],
                         [['B', '1000', '1100', '-100', 'excess payout']])
        status, _, response = self.request('POST', body='settled=')
        self.assertEqual(status, 200)
        self.assertIn('Settlement lines: enter 1 to 200 complete rows.', response.decode())
        self.assertIn('role="alert"', response.decode())

    def test_http_rejects_unknown_routes_and_invalid_requests(self):
        for method in ('GET', 'POST'):
            with self.subTest(method=method):
                self.assertEqual(self.request(method, '/unknown')[0], 404)
        for length, expected in (('64001', 413), ('-1', 413), ('invalid', 400)):
            with self.subTest(length=length):
                self.assertEqual(self.request('POST', body=b'', headers={'Content-Length': length})[0], expected)
        self.assertEqual(self.request('POST', body=b'events=\xff')[0], 400)


if __name__ == '__main__':
    unittest.main()
