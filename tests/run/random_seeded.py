# random outputs for explicit seeds must equal CPython
import random
for s in [0, 1, 42, -5, 4294967299]:
    random.seed(s)
    print("seed", s)
    print(random.getrandbits(0), random.getrandbits(1), random.getrandbits(7), random.getrandbits(32), random.getrandbits(63))
    print(random.random(), random.randrange(10), random.randrange(-5, 5), random.randrange(-5, 5, 2), random.randrange(10, 0, -3))
    print(random.randint(-10, 10), random.choice(["a", "b", "c", "d"]), random.choice("xyz"))
    print(random.uniform(-1, 1), random.gauss(0, 1), random.gauss(2, 3))
    print(random.normalvariate(), random.normalvariate(1, 4))
    xs = [1, 2, 3, 4, 5, 6]
    random.shuffle(xs)
    print(xs)
    print(random.sample(range(10), 4), random.sample([9, 8, 7, 6, 5], 5))
    print(random.choices(["a", "b", "c"], weights=[1, 2, 3], k=5))
    print(random.choices([1, 2, 3, 4], k=3))
    print(random.choices([10, 20, 30], cum_weights=[1, 3, 6], k=4))
