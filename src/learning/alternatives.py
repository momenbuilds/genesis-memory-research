from collections import Counter, defaultdict
from heapq import nlargest


class Alternatives:
    def __init__(self, k):
        self.adv = [0.]*k
        self.skill = [0]*k
        self.count = defaultdict(Counter)
        self.global_count = Counter()
        self.raw = []

    def record(self, x, y):
        for i, b in enumerate(x):
            sign = 1 if b == y else -1
            self.skill[i] += sign
            self.adv[i] = .90*self.adv[i]+sign
        self.count[x][y] += 1
        self.global_count[y] += 1
        self.raw.append((sum(b << i for i,b in enumerate(x)), y))

    def read(self, x):
        key = sum(b << i for i,b in enumerate(x))
        nearest = nlargest(8, ((-(key ^ z).bit_count(), i, y)
                               for i,(z,y) in enumerate(self.raw)))
        counts = self.count.get(x, self.global_count)
        return dict(none=1, last=self.raw[-1][1] if self.raw else 1,
                    A=x[max(range(len(x)), key=self.adv.__getitem__)],
                    B=int(counts[1] >= counts[0]),
                    D=x[max(range(len(x)), key=self.skill.__getitem__)],
                    E=int(2*sum(y for _,_,y in nearest) >= len(nearest)),
                    recent=int(2*sum(y for _,y in self.raw[-8:]) >= min(len(self.raw),8)))
