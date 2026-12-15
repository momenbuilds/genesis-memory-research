import random


def stream(seed, mode, steps, bits=4, noise=.1, period=48):
    rng = random.Random(seed)
    rule = rng.randrange(bits*2)
    for t in range(steps):
        if mode == 'drift' and t and t % period == 0:
            rule = (rule + rng.randrange(1, bits*2)) % (bits*2)
        z = tuple(rng.randrange(2) for _ in range(bits))
        x = z + tuple(1-b for b in z)
        y = z[0]^z[1] if mode == 'xor' else x[rule]
        yield x, y, y ^ int(rng.random() < noise)
