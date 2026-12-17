# random.randrange of a float raises TypeError
import random
print("before")
random.seed(1)
print(random.randrange(1.0, 5))
