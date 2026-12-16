"""Exact two-sided paired sign test (no dependencies)."""
from math import comb

def sign_test(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)

if __name__ == "__main__":
    import sys
    w, l = int(sys.argv[1]), int(sys.argv[2])
    print(sign_test(w, l))
