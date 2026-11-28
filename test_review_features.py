import re
import unittest

from app import render


EXAMPLE = {
    "events": "A,A-01,1000\nB-101,B-01,1000\nC-102,C-01,1000\nC-103,D-01,300",
    "settled": "S-01,A,500\nS-02,A,500\nS-03,B-101,900\nS-04,C-102,1300",
}


class ReviewFeatureTests(unittest.TestCase):
    def payments(self, page, heading):
        section = page.split(f"<h2>{heading}</h2>", 1)[1].split("</section>", 1)[0]
        return re.findall(r"<tr><td>([^<]+)</td>", section)

    def test_triage_ranks_by_size_and_keeps_input_order_for_ties(self):
        page = render(EXAMPLE)

        self.assertEqual(
            self.payments(page, "Follow-up exceptions"), ["C102", "C103", "B101"]
        )
        self.assertEqual(self.payments(page, "All payments"), ["A", "B101", "C102", "C103"])

    def test_reference_search_is_partial_and_ignores_case_and_hyphens(self):
        page = render({**EXAMPLE, "filter_reference": " c-10 "})

        self.assertEqual(self.payments(page, "All payments"), ["C102", "C103"])

    def test_filters_can_be_combined(self):
        page = render({
            **EXAMPLE,
            "filter_reference": "c-10",
            "filter_status": "excess payout",
            "filter_amount": "-300",
        })

        self.assertEqual(self.payments(page, "Follow-up exceptions"), ["C102"])
        self.assertEqual(self.payments(page, "All payments"), ["C102"])
        self.assertIn('value="excess payout" selected', page)
        self.assertEqual(self.payments(page, "Refund review"), ["A", "B"])

    def test_amount_matches_any_amount_column_exactly(self):
        cases = [
            ("1000", ["A", "B101", "C102"]),
            ("1300", ["C102"]),
            ("-300", ["C102"]),
            ("0", ["A", "C103"]),
            ("30", []),
        ]
        for amount, expected in cases:
            with self.subTest(amount=amount):
                page = render({**EXAMPLE, "filter_amount": amount})
                self.assertEqual(self.payments(page, "All payments"), expected)

    def test_matched_filter_leaves_follow_up_empty(self):
        page = render({**EXAMPLE, "filter_status": "matched"})

        self.assertEqual(self.payments(page, "All payments"), ["A"])
        self.assertEqual(self.payments(page, "Follow-up exceptions"), [])

    def test_invalid_filter_amount_shows_a_clear_message(self):
        page = render({**EXAMPLE, "filter_amount": "10.5"})

        self.assertIn("Filter amount must be a whole number in paise.", page)

    def test_clear_filters_keeps_edited_input_rows(self):
        page = render({
            **EXAMPLE,
            "filter_reference": "B101",
            "filter_status": "matched",
            "filter_amount": "99",
            "clear_filters": "1",
        })

        self.assertEqual(self.payments(page, "All payments"), ["A", "B101", "C102", "C103"])
        self.assertIn('name="events-0" value="C-103"', page)
        self.assertIn('name="events-1" value="D-01"', page)
        self.assertNotIn('value="B101"', page)
        self.assertNotIn('value="matched" selected', page)

    def test_separate_boxes_keep_rows_in_order_and_allow_signed_amounts(self):
        page = render({}, form={
            "events-0": ["Q-X", "Q-X", "Q-X"],
            "events-1": ["sale", "sale", "refund"],
            "events-2": ["1000", "1000", "-100"],
            "settled-0": ["S-01"],
            "settled-1": ["QX"],
            "settled-2": ["900"],
            "refunds-0": ["Q-X"],
            "refunds-1": ["1000"],
            "refunds-2": ["100"],
        })

        self.assertIn("<td>QX</td><td>900</td><td>900</td><td>0</td><td>matched</td>", page)
        self.assertIn("<td>Q-X</td><td>partial</td>", page)
        self.assertIn('name="events-1" value="refund"', page)
        self.assertIn('value="-100" aria-label="Signed amount (paise)"', page)

    def test_each_input_box_has_a_visible_label_in_every_row(self):
        page = render({})
        for name, label, count in (
            ("events-0", "Payment reference", 4),
            ("events-1", "Event ID", 4),
            ("events-2", "Signed amount (paise)", 4),
            ("settled-0", "Line ID", 4),
            ("settled-1", "Payment reference", 4),
            ("settled-2", "Settled amount (paise)", 4),
            ("refunds-0", "Payment reference", 3),
            ("refunds-1", "Amount captured (paise)", 3),
            ("refunds-2", "Cumulative refund (paise)", 3),
        ):
            with self.subTest(name=name):
                field = f'<label class="entry-field"><span>{label}</span><input name="{name}"'
                self.assertEqual(page.count(field), count)
        self.assertNotIn("<textarea", page)

    def test_missing_box_shows_error_without_dropping_the_other_cells(self):
        page = render({}, form={
            "events-0": ["PAY-1", "PAY-2"],
            "events-1": ["E-01", "E-02"],
            "events-2": ["1000"],
        })

        self.assertIn("Payment notifications: enter 1 to 200 complete rows.", page)
        self.assertIn('name="events-0" value="PAY-2"', page)
