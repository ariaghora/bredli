# random.choices weights length mismatch
import random
print("before")
random.seed(1)
print(random.choices([1, 2], weights=[1], k=2))
