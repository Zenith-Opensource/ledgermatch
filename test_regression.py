import unittest
from workflows import net, state, match, priority

class RegressionTests(unittest.TestCase):

    def test_net(self):
        self.assertEqual(net([("A",500),("A",500)]),500)
        self.assertEqual(net([("A",500),("B",500)]),1000)

    def test_state(self):
        self.assertEqual(state(1000,300),"partial")
        self.assertEqual(state(1000,1001),"invalid")

    def test_match(self):
        self.assertEqual(match("A",1000,[("A",500),("A",500)]),"matched")
        self.assertEqual(match("A-1",0,[("a1",0)]),"matched")

    def test_priority(self):
        self.assertEqual(priority(0),"No action")
        self.assertEqual(priority(100),"Low")
        self.assertEqual(priority(499),"Low")
        self.assertEqual(priority(500),"Medium")
        self.assertEqual(priority(999),"Medium")
        self.assertEqual(priority(1000),"High")