
import unittest
from workflows import net, state, match


class TestRegression(unittest.TestCase):

    def test_duplicate_event_counted_once(self):
        events = [
            ("A-01", 1000),
            ("A-01", 1000),
            ("B-01", 500)
        ]
        self.assertEqual(net(events), 1500)

    def test_invalid_refund(self):
        self.assertEqual(state(1000, -1), "invalid")
        self.assertEqual(state(1000, 1001), "invalid")

    def test_multiple_settlement_rows(self):
        rows = [
            (" PAY-49 ", 1783),
            ("Pay49", 50)
        ]
        self.assertEqual(match("pay-49", 1833, rows), "matched")

    def test_missing_settlement(self):
        self.assertEqual(match("PAY-50", 1000, []), "missing")

    
    def test_net_handles_negative_reversal(self):
        events = [
            ("A-01", 1000),
            ("A-02", -200)
        ]
        self.assertEqual(net(events), 800)

    def test_fully_refunded_payment(self):
        self.assertEqual(state(1000, 1000), "refunded")

    def test_short_settlement(self):
        rows = [("PAY-10", 700)]
        self.assertEqual(match("PAY-10", 1000, rows), "short")

    def test_excess_settlement(self):
        rows = [("PAY-11", 1200)]
        self.assertEqual(match("PAY-11", 1000, rows), "excess")



if __name__ == "__main__":
    unittest.main()
