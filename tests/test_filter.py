import itertools as it
import unittest
from src.context.certificate import decide
from src.memory.filter import replay, suffix, emit


class Log:
    def __init__(self, rows):
        self.n = 0
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        assert i == len(self.rows)-1-self.n
        self.n += 1
        return self.rows[i]


class Test(unittest.TestCase):
    def test_all(self):
        bits = list(it.product([0,1],repeat=2))
        alphabet = [emit(x,1) for x in bits]
        for t in range(5):
            for rows in it.product(alphabet,repeat=t):
                for reset,x in it.product((1,2,32),bits):
                    log=Log(rows)
                    a,n=decide(log,x,reset)
                    self.assertEqual(n,log.n)
                    self.assertEqual(a,replay(rows,x,reset)[0])
                    b,m=suffix(rows,x,reset)
                    self.assertEqual(a,b)
                    self.assertLessEqual(n,m)

    def test_long_ambiguous(self):
        log = [(1,1)]*256
        self.assertEqual(decide(log,(0,1)),(1,256))

    def test_retraction(self):
        rows = [(1,9),(9,1),(1,9),(1,9),(9,1)]
        for i in range(5):
            revised = rows[:i]+rows[i+1:]
            self.assertEqual(decide(revised,(1,0))[0], replay(revised,(1,0))[0])
