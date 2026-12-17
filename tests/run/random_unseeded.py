# unseeded random and seed() with no argument: only value-independent observations
import random
print(0.0 <= random.random() < 1.0)
random.seed()
print(0.0 <= random.random() < 1.0)
print(random.choice([7]), random.randint(5, 5), random.sample([1], 1), random.choices([9], k=2))
xs = [1, 2, 3]
random.shuffle(xs)
print(sorted(xs), len(xs))
print(isinstance(random.gauss(), float), isinstance(random.getrandbits(8), int))
