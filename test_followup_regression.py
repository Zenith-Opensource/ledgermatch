import unittest
import product

def _refs(*values):
    if hasattr(product, "normalized"):
        return {product.normalized(v) for v in values}
    return set(values)

class FollowUpNotesRegressionTests(unittest.TestCase):
    def test_normal_case_and_comma_inside_note(self):
        known_refs = {"A", "B"}
        text = "B, Asked bank on Monday, waiting for reply\n  a , Checked settlement  "
        result = product.parse_notes(text, known_refs)
        self.assertEqual(
            result,
            {
                "B": "Asked bank on Monday, waiting for reply",
                "A": "Checked settlement",
            },
        )

    def test_multiple_notes_same_reference_join_with_pipe(self):
        known_refs = {"B"}
        text = "B, First call to bank\nb, Second follow-up sent"
        result = product.parse_notes(text, known_refs)
        self.assertEqual(result, {"B": "First call to bank | Second follow-up sent"})

    def test_empty_note_raises_value_error(self):
        known_refs = {"B"}
        with self.assertRaises(ValueError):
            product.parse_notes("B,   ", known_refs)

    def test_unknown_reference_raises_value_error(self):
        known_refs = {"A", "B"}
        with self.assertRaises(ValueError):
            product.parse_notes("Z, Missing reference note", known_refs)

    def test_note_exceeding_max_length_raises_value_error(self):
        known_refs = {"B"}
        too_long = "x" * (product.MAX_NOTE + 1)
        with self.assertRaises(ValueError):
            product.parse_notes(f"B, {too_long}", known_refs)


if __name__ == "__main__":
    unittest.main()