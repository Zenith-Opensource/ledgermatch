import unittest
import csv
from io import StringIO

from workflows import net, state, match, normalized
from app import create_csv


class TestNet(unittest.TestCase):

    def test_first_event_is_counted(self):
        events = [("E1", 100), ("E2", 200)]
        self.assertEqual(net(events), 300)

    def test_duplicate_event_is_not_counted_twice(self):
        events = [("E1", 100), ("E1", 100)]
        self.assertEqual(net(events), 100)

    def test_first_occurrence_is_used(self):
        events = [("E1", 100), ("E1", 500)]
        self.assertEqual(net(events), 100)

    def test_different_ids_with_same_amount_are_counted(self):
        events = [("E1", 100), ("E2", 100)]
        self.assertEqual(net(events), 200)

    def test_negative_amount_is_counted(self):
        events = [("E1", 100), ("E2", -30)]
        self.assertEqual(net(events), 70)


class TestState(unittest.TestCase):

    def test_zero_refund_is_captured(self):
        self.assertEqual(state(100, 0), "captured")

    def test_partial_refund(self):
        self.assertEqual(state(100, 40), "partial")

    def test_full_refund(self):
        self.assertEqual(state(100, 100), "refunded")

    def test_zero_capture_is_invalid(self):
        self.assertEqual(state(0, 0), "invalid")

    def test_negative_capture_is_invalid(self):
        self.assertEqual(state(-100, 0), "invalid")

    def test_negative_refund_is_invalid(self):
        self.assertEqual(state(100, -10), "invalid")

    def test_refund_greater_than_capture_is_invalid(self):
        self.assertEqual(state(100, 150), "invalid")


class TestMatch(unittest.TestCase):

    def test_matching_reference(self):
        rows = [("ABC123", 100)]
        self.assertEqual(match("ABC123", 100, rows), "matched")

    def test_reference_ignores_case(self):
        rows = [("abc123", 100)]
        self.assertEqual(match("ABC123", 100, rows), "matched")

    def test_reference_ignores_hyphens_and_spaces(self):
        rows = [("AB-C123", 100)]
        self.assertEqual(match(" ab-c123 ", 100, rows), "matched")

    def test_multiple_rows_are_added(self):
        rows = [("ABC123", 40), ("ABC123", 60)]
        self.assertEqual(match("ABC123", 100, rows), "matched")

    def test_missing_reference(self):
        rows = [("XYZ789", 100)]
        self.assertEqual(match("ABC123", 100, rows), "missing")

    def test_short_payment(self):
        rows = [("ABC123", 80)]
        self.assertEqual(match("ABC123", 100, rows), "short")

    def test_excess_payment(self):
        rows = [("ABC123", 120)]
        self.assertEqual(match("ABC123", 100, rows), "excess")

    def test_zero_value_row_is_not_missing(self):
        rows = [("ABC123", 0)]
        self.assertEqual(match("ABC123", 100, rows), "short")


class TestNormalized(unittest.TestCase):

    def test_normalizes_reference(self):
        self.assertEqual(normalized(" ab-c123 "), "ABC123")


class TestCreateCSV(unittest.TestCase):

    def test_csv_contains_section_title_and_headers(self):
        tables = [
            ("Payments", ["Reference", "Amount"], [["ABC123", 100]])
        ]

        result = create_csv(tables)
        rows = list(csv.reader(StringIO(result)))

        self.assertEqual(rows[0], ["Payments"])
        self.assertEqual(rows[1], ["Reference", "Amount"])
        self.assertEqual(rows[2], ["ABC123", "100"])

    def test_csv_contains_all_records(self):
        tables = [
            ("Payments", ["Reference", "Amount"], [
                ["ABC123", 100],
                ["XYZ789", 200]
            ])
        ]

        result = create_csv(tables)
        rows = list(csv.reader(StringIO(result)))

        self.assertIn(["ABC123", "100"], rows)
        self.assertIn(["XYZ789", "200"], rows)

    def test_csv_contains_multiple_sections(self):
        tables = [
            ("Payments", ["Reference", "Amount"], [["ABC123", 100]]),
            ("Refunds", ["Reference", "Refund"], [["XYZ789", 50]])
        ]

        result = create_csv(tables)
        rows = list(csv.reader(StringIO(result)))

        self.assertIn(["Payments"], rows)
        self.assertIn(["Refunds"], rows)
        self.assertIn(["ABC123", "100"], rows)
        self.assertIn(["XYZ789", "50"], rows)


if __name__ == "__main__":
    unittest.main()
