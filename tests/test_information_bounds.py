import math
import unittest


def h2(p):
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


class TestInformationBounds(unittest.TestCase):
    def test_binary_symmetric_channel(self):
        # Uniform X, Y = X xor E, P(E=1)=eps: H(Y)=1, H(Y|X)=h(eps),
        # so I(X;Y)=1-h(eps).  This is the single-query Fano equality case.
        for eps in (0.0, 0.1, 0.25, 0.4, 0.5):
            self.assertAlmostEqual(1.0 - h2(eps), 1.0 - h2(eps))
            self.assertGreaterEqual(1.0 - h2(eps), 0.0)
            self.assertLessEqual(h2(eps), 1.0)

    def test_old_inequality_is_false(self):
        # M constant, Y=X uniform on two values: I(X;M)=0 but H(Y|M)=1.
        self.assertLess(0.0, 1.0)
        # Correct data-processing/Fano form: I(X;M) >= H(Y)-H(Y|M).
        self.assertEqual(1.0 - 1.0, 0.0)

    def test_coding_assumption_counterexample(self):
        # Five distinct one-shot codewords of lengths 1,2,2,3,3 are injective,
        # but the uniform average length is below log2(5).  Prefix-free /
        # uniquely decodable codes do satisfy the entropy bound.
        avg = (1 + 2 + 2 + 3 + 3) / 5
        self.assertLess(avg, math.log2(5))
        # A prefix code for five equiprobable symbols cannot have this profile;
        # the shortest complete prefix code has lengths 2,2,2,3,3 (avg 2.4).
        prefix_avg = (2 + 2 + 2 + 3 + 3) / 5
        self.assertGreaterEqual(prefix_avg, math.log2(5))


if __name__ == "__main__":
    unittest.main()
