# random.choice on an empty sequence
import random
print("before")
random.seed(1)
xs: list[int] = []
print(random.choice(xs))
