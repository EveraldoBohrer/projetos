import unittest
from engine import simulate
class RiskTests(unittest.TestCase):
    def test_stop(self):
        trades, pos, pnl = simulate([(0,100),(1,100),(2,120)], [lambda r,i:True],1,20,3,5,0,'SHORT')
        self.assertAlmostEqual(pnl,-4)
    def test_no_signal(self):
        self.assertEqual(simulate([(0,100),(1,101)],[lambda r,i:False],1,20,3,5,0,'LONG'),([],None,0))
    def test_fees(self):
        trades,pos,pnl=simulate([(0,100),(1,100),(2,90),(3,95)],[lambda r,i:True],1,20,3,5,.001,'SHORT')
        self.assertAlmostEqual(pnl,.961)
