
import unittest
from multi_currency import (
    convert_to_paise,
    calculate_fee,
    reconcile,
    reconcile_transaction
)


class TestMultiCurrency(unittest.TestCase):

    # Currency conversion tests
    def test_usd_conversion(self):
        self.assertEqual(convert_to_paise(10000, "USD", "83"), 830000)

    def test_eur_conversion(self):
        self.assertEqual(convert_to_paise(10000, "EUR", "90"), 900000)

    def test_gbp_conversion(self):
        self.assertEqual(convert_to_paise(10000, "GBP", "105"), 1050000)

    def test_jpy_conversion(self):
        self.assertEqual(convert_to_paise(1000, "JPY", "0.55"), 55000)

    def test_inr_conversion(self):
        self.assertEqual(convert_to_paise(10000, "INR", "1"), 10000)

    def test_aed_conversion(self):
        self.assertEqual(convert_to_paise(10000, "AED", "22.5"), 225000)

    def test_cad_conversion(self):
        self.assertEqual(convert_to_paise(10000, "CAD", "60"), 600000)

    def test_aud_conversion(self):
        self.assertEqual(convert_to_paise(10000, "AUD", "55"), 550000)

    def test_sgd_conversion(self):
        self.assertEqual(convert_to_paise(10000, "SGD", "62"), 620000)

    def test_rounding(self):
        self.assertEqual(convert_to_paise(1, "USD", "83.333"), 83)

    # Validation tests
    def test_unsupported_currency(self):
        with self.assertRaises(ValueError):
            convert_to_paise(100, "XYZ", "83")

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            convert_to_paise(-100, "USD", "83")

    def test_zero_exchange_rate(self):
        with self.assertRaises(ValueError):
            convert_to_paise(100, "USD", "0")

    def test_negative_exchange_rate(self):
        with self.assertRaises(ValueError):
            convert_to_paise(100, "USD", "-83")

    def test_invalid_inr_rate(self):
        with self.assertRaises(ValueError):
            convert_to_paise(100, "INR", "83")

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            convert_to_paise("abc", "USD", "83")

    def test_non_finite_amount(self):
        with self.assertRaises(ValueError):
            convert_to_paise("NaN", "USD", "83")

    def test_non_finite_rate(self):
        with self.assertRaises(ValueError):
            convert_to_paise(100, "USD", "Infinity")

    # Gateway fee tests
    def test_gateway_fee(self):
        self.assertEqual(calculate_fee(830000, 10000), 820000)

    def test_fee_equal_to_amount(self):
        self.assertEqual(calculate_fee(10000, 10000), 0)

    def test_fee_exceeds_amount(self):
        with self.assertRaises(ValueError):
            calculate_fee(10000, 11000)

    def test_negative_fee(self):
        with self.assertRaises(ValueError):
            calculate_fee(10000, -100)

    # Settlement reconciliation tests
    def test_matched(self):
        self.assertEqual(reconcile(820000, 820000)["result"], "matched")

    def test_short(self):
        self.assertEqual(reconcile(820000, 800000)["result"], "short")

    def test_excess(self):
        self.assertEqual(reconcile(820000, 840000)["result"], "excess")

    def test_missing(self):
        self.assertEqual(reconcile(820000, 0)["result"], "missing")

    def test_zero_balances(self):
        self.assertEqual(reconcile(0, 0)["result"], "matched")

    # Full transaction test
    def test_full_transaction(self):
        result = reconcile_transaction(
            10000, "USD", "83", 10000, 820000
        )
        self.assertEqual(result["result"], "matched")


if __name__ == "__main__":
    unittest.main()
