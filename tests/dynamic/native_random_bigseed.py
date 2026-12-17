import _random
from itertools import accumulate, repeat

BIG = 2**100 + 7
for seed in [0, 42, BIG, -5]:
    r = _random.Random(seed)
    print('seed', seed, r.random(), r.random())
    print('  bits', r.getrandbits(1), r.getrandbits(32), r.getrandbits(33), r.getrandbits(64), r.getrandbits(100))
    print('  bits200', r.getrandbits(200))
    st = r.getstate()
    print('  state', st[0], st[1], st[-2], st[-1])
r = _random.Random(42)
r.seed(BIG)
print('reseed', r.random())
print(list(accumulate([1, 2, 3, 4])), list(repeat('a', 3)), list(accumulate([0.1, 0.2, 0.3])))
print(list(accumulate([BIG, BIG])))
