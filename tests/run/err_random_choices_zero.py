# random.choices total weight zero
import random
print("before")
random.seed(1)
print(random.choices([1, 2], weights=[0, 0], k=2))
