import unittest

from money import format_paise, format_settled, safe_ratio


class MoneyFormatTests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(format_paise(0), "₹0")

    def test_under_thousand_rupees(self):
        self.assertEqual(format_paise(5), "₹0.05")
        self.assertEqual(format_paise(100), "₹1")
        self.assertEqual(format_paise(99900), "₹999")
        self.assertEqual(format_paise(99950), "₹999.50")

    def test_thousands_and_lakh(self):
        self.assertEqual(format_paise(100000), "₹1,000")
        self.assertEqual(format_paise(10000000), "₹1,00,000")
        self.assertEqual(format_paise(123456750), "₹12,34,567.50")

    def test_one_crore_and_above(self):
        self.assertEqual(format_paise(1000000000), "₹1,00,00,000")
        self.assertEqual(format_paise(12345678905), "₹12,34,56,789.05")

    def test_negative_amounts(self):
        self.assertEqual(format_paise(-500), "-₹5")
        self.assertEqual(format_paise(-1050), "-₹10.50")
        self.assertEqual(format_paise(-10000000), "-₹1,00,000")

    def test_rejects_floats_and_bools(self):
        with self.assertRaises(TypeError):
            format_paise(10.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            format_paise(True)  # type: ignore[arg-type]

    def test_format_settled(self):
        self.assertEqual(format_settled(None), "No settlement row")
        self.assertEqual(format_settled(0), "₹0")
        self.assertEqual(format_settled(10000000), "₹1,00,000")

    def test_safe_ratio(self):
        self.assertEqual(safe_ratio(0, 0, as_percent=True), 0.0)
        self.assertEqual(safe_ratio(10, 0), 0.0)
        self.assertEqual(safe_ratio(3, 4, as_percent=True), 75.0)
        self.assertEqual(safe_ratio(1, 3, as_percent=True), 33.3)


if __name__ == "__main__":
    unittest.main()
