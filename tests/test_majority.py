import itertools,unittest
from src.memory.filter import replay
from src.compression.majority import batch


class TestBatch(unittest.TestCase):
    def test_dominance(self):
        xs=list(itertools.product((0,1),repeat=2))
        for n in range(5):
            for log in itertools.product(list(itertools.product((1,9),repeat=2)),repeat=n):
                self.assertEqual(batch(log,xs,'majority')[0],[replay(log,x)[0] for x in xs])

    def test_tie(self):
        self.assertIsNone(batch([(1,1)]*64,[(1,0)],'majority')[-1])
