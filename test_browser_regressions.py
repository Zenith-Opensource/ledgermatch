import unittest

from app import render


class BrowserRegressionTests(unittest.TestCase):
    def follow_up(self, page):
        return page.split("<h2>Follow-up exceptions</h2>")[1].split(
            "<h2>All payments</h2>"
        )[0]

    def test_default_example_keeps_a_and_follows_up_only_b(self):
        page = render({})
        a_row = "<tr><td>A</td><td>1000</td><td>1000</td><td>0</td><td>matched</td></tr>"
        b_row = "<tr><td>B</td><td>1000</td><td>900</td><td>100</td><td>short</td></tr>"

        self.assertNotIn("<td>A</td>", self.follow_up(page))
        self.assertIn(b_row, self.follow_up(page))
        self.assertIn(a_row, page.split("<h2>All payments</h2>")[1])
        self.assertIn(b_row, page.split("<h2>All payments</h2>")[1])
        self.assertIn("<td>B</td><td>partial</td>", page)

    def test_matching_and_excess_payouts_in_follow_up(self):
        exact = render({"settled": "S-01,A,500\nS-02,A,500\nS-03,B,1000"})
        excess = render({"settled": "S-01,a-,500\nS-02,A,500\nS-03,b-,1100"})

        self.assertIn("No items to show.", self.follow_up(exact))
        self.assertIn(
            "<td>B</td><td>1000</td><td>1100</td><td>-100</td><td>excess payout</td>",
            self.follow_up(excess),
        )

    def test_missing_line_and_zero_line_have_different_statuses(self):
        missing = render({"settled": "S-01,A,500\nS-02,A,500"})
        zero = render({"settled": "S-01,A,500\nS-02,A,500\nS-03,B,0"})

        self.assertIn(
            "<td>B</td><td>1000</td><td>0</td><td>1000</td><td>missing</td>",
            self.follow_up(missing),
        )
        self.assertIn(
            "<td>B</td><td>1000</td><td>0</td><td>1000</td><td>short</td>",
            self.follow_up(zero),
        )

    def test_invalid_settlement_input_shows_feedback(self):
        cases = [
            ("S-01,A,500\nS-01,A,500", "Settlement line IDs must be unique"),
            ("", "Settlement lines: enter 1 to 200 complete rows."),
            ("S-01,A,nope", "Settlement lines, row 1"),
        ]
        for rows, message in cases:
            with self.subTest(rows=rows):
                page = render({"settled": rows})
                self.assertIn("Check your input", page)
                self.assertIn(message, page)
                self.assertNotIn("<h2>Follow-up exceptions</h2>", page)
