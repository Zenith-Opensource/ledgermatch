import unittest
import product


class TestPaymentExceptionWorkQueue(unittest.TestCase):

    def test_missing_settlement_is_critical_open(self):
        data = {
            "events": [["PAY-1", "CAP-1", "1000"]],
            "settled": [["S-1", "OTHER", "1000"]],
            "refunds": [["PAY-1", "1000", "0"]]
        }

        tables = product.evaluate(data)

        queue = next(
            rows for title, headers, rows in tables
            if title == "Payment Exception Work Queue"
        )

        headers = [
            "Payment", "Expected (paise)", "Settled (paise)",
            "Settlement result", "Refund state",
            "Priority", "Reason", "Status"
        ]

        entry = dict(zip(headers, queue[0]))

        self.assertEqual(entry["Priority"], "Critical")
        self.assertEqual(entry["Status"], "open")


if __name__ == "__main__":
    unittest.main()