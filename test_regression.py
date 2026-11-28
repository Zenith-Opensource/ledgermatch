import unittest
from workflows import net, state, match, priority

class RegressionTests(unittest.TestCase):

    def test_duplicate(self):
        self.assertEqual(net([("A",500),("A",500)]),500)

    def test_refund(self):
        self.assertEqual(state(1000,300),"partial")

    def test_settlement(self):
        self.assertEqual(match("A",1000,[("A",1000)]),"matched")

    def test_priority(self):
        self.assertEqual(priority(0),"No action")
        self.assertEqual(priority(100),"Low")
        self.assertEqual(priority(499),"Low")
        self.assertEqual(priority(500),"Medium")
        self.assertEqual(priority(999),"Medium")
        self.assertEqual(priority(1000),"High")