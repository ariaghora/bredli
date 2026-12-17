# random.sample rejects a set as the population
import random
print("before")
random.seed(1)
print(random.sample({1, 2}, 1))
