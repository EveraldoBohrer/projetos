import unittest
from engine import simulate
class EngineTest(unittest.TestCase):
    def test_short_trailing(self):
        trades,pos,pnl=simulate([(0,100),(1,100),(2,90),(3,95)],[lambda r,i:True],1,20,3,5,0,"SHORT")
        self.assertEqual(len(trades),1)
        self.assertAlmostEqual(pnl,1)
if __name__=="__main__": unittest.main()
