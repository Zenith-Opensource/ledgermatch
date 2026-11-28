"""Regression tests for the reviewer follow-up notes feature."""

import unittest
import csv
from io import StringIO

from product import FIELDS, evaluate
from workflows import match, state


def example_data():
    return {key: list(csv.reader(StringIO(example))) for key, _label, _hint, example in FIELDS}


class FollowUpNotesTests(unittest.TestCase):
    def test_reconciliation_summary_counts_outcomes_and_total_difference(self):
        tables = evaluate(example_data())
        summary = next(table for table in tables if table[0] == "Reconciliation summary")

        self.assertEqual(
            summary[2],
            [
                ("matched", 1, 0),
                ("short", 1, 100),
                ("excess", 0, 0),
                ("missing", 0, 0),
                ("total", 2, 100),
            ],
        )

    def test_reconciliation_summary_reports_missing_settlement(self):
        data = example_data()
        data["settled"] = [['S-01', 'A', '1000']]
        tables = evaluate(data)
        summary = next(table for table in tables if table[0] == "Reconciliation summary")

        self.assertEqual(summary[2][3], ("missing", 1, 1000))

    def test_nonpositive_capture_is_invalid(self):
        self.assertEqual(state(0, 0), "invalid")
        self.assertEqual(state(-1, 0), "invalid")

    def test_note_is_shown_for_a_known_payment(self):
        data = example_data()
        data["notes"] = [['B', 'Ask the bank about the 100 paise shortfall']]

        tables = evaluate(data)
        notes_table = next(table for table in tables if table[0] == "Reviewer follow-up notes")

        self.assertEqual(
            notes_table[2],
            [("B", "Ask the bank about the 100 paise shortfall")],
        )

    def test_note_can_use_a_normalized_payment_reference(self):
        data = example_data()
        data["notes"] = [['b', 'Check payout']]

        tables = evaluate(data)
        notes_table = next(table for table in tables if table[0] == "Reviewer follow-up notes")

        self.assertEqual(notes_table[2], [("b", "Check payout")])

    def test_unknown_payment_reference_is_rejected(self):
        data = example_data()
        data["notes"] = [['UNKNOWN', 'Check this payment']]

        with self.assertRaisesRegex(ValueError, "unknown payment reference"):
            evaluate(data)

    def test_empty_note_is_rejected(self):
        data = example_data()
        data["notes"] = [['B', '   ']]

        with self.assertRaisesRegex(ValueError, "note cannot be empty"):
            evaluate(data)

    def test_present_zero_value_settlement_is_not_missing(self):
        self.assertEqual(match("TX-3", 0, [("TX3", 0)]), "matched")


if __name__ == "__main__":
    unittest.main()
