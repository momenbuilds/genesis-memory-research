import unittest
from itertools import product
from src.context.bounded import bounded
from src.context.certificate import decide
from src.memory.filter import replay


class BoundsTest(unittest.TestCase):
    def test_example(self):
        log=[(1,9),(9,1)]
        self.assertEqual(decide(log,(1,0)),(1,2))
        self.assertEqual(bounded(log,(1,0),9),(1,1))

    def test_brute(self):
        alphabet=list(product((1,3),repeat=2))
        for n in range(4):
            for log in product(alphabet,repeat=n):
                for votes in product((0,1),repeat=2):
                    for r in (1,2,32):
                        a,l=bounded(log,votes,3,r)
                        self.assertEqual(a,replay(log,votes,r)[0])
                        self.assertLessEqual(l,decide(log,votes,r)[1])
                        for t in range(l+1):
                            tails=log[n-t:]
                            possible={replay(p+tails,votes,r)[0] for p in product(alphabet,repeat=n-t)}
                            self.assertEqual(len(possible)==1,t==l)
