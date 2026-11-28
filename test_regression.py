import unittest
import workflows
from product import lookup


class NetRegressionTests(unittest.TestCase):
    def test_regression_net_00(self):
        self.assertEqual(workflows.net([("a", 100), ("a", 100)]), 100)

    def test_regression_net_01(self):
        self.assertEqual(workflows.net([("a", 101), ("b", -1), ("b", -1)]), 100)

    def test_regression_net_02_empty(self):
        self.assertEqual(workflows.net([]), 0)

    def test_regression_net_03_duplicate_not_adjacent(self):
        self.assertEqual(workflows.net([("a", 100), ("b", 50), ("a", 100)]), 150)

    def test_regression_net_04_same_amount_different_ids(self):
        self.assertEqual(workflows.net([("a", 114), ("b", 114)]), 228)


class StateRegressionTests(unittest.TestCase):
    def test_regression_state_00(self):
        self.assertEqual(workflows.state(*[1000001, 100001]), "partial")

    def test_regression_state_01(self):
        self.assertEqual(workflows.state(*[108, -6]), "invalid")

    def test_regression_state_02_no_refund(self):
        self.assertEqual(workflows.state(100, 0), "captured")

    def test_regression_state_03_full_refund(self):
        self.assertEqual(workflows.state(100, 100), "refunded")

    def test_regression_state_04_one_over(self):
        self.assertEqual(workflows.state(100, 101), "invalid")

    def test_regression_state_05_negative_refund(self):
        self.assertEqual(workflows.state(100, -1), "invalid")


class MatchRegressionTests(unittest.TestCase):
    def test_regression_match_00_case_and_spaces(self):
        self.assertEqual(workflows.match("tx-100", 100, [[" TX100 ", 100]]), "matched")

    def test_regression_match_01_near_miss_reference(self):
        self.assertEqual(workflows.match("tx-100", 100, [["tx-10", 100]]), "missing")

    def test_regression_match_02_rows_add_up(self):
        self.assertEqual(
            workflows.match("tx-100", 100, [["tx-100", 60], ["TX100", 40]]), "matched"
        )

    def test_regression_match_03_short(self):
        self.assertEqual(workflows.match("tx-100", 100, [["tx-100", 90]]), "short")

    def test_regression_match_04_excess(self):
        self.assertEqual(workflows.match("tx-100", 100, [["tx-100", 110]]), "excess")

    def test_regression_match_05_no_rows(self):
        self.assertEqual(workflows.match("tx-100", 100, []), "missing")

class SearchRegressionTests(unittest.TestCase):
    DATA = {'refunds': [['A', '1000', '200'], ['B', '500', '0']]}

    def test_search_found_ignores_case_and_spaces(self):
        self.assertEqual(lookup(self.DATA, ' a ')[2], [('A', 1000, 200, 800, 'partial')])

    def test_search_unknown_reference(self):
        self.assertEqual(lookup(self.DATA, 'Z')[2], [])
        
    def test_search_empty_query(self):
        self.assertEqual(lookup(self.DATA, '')[2], [])

if __name__ == "__main__":
    unittest.main()