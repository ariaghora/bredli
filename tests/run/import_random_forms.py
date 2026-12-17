# random import forms: import, import as, from import with alias
import random
import random as r
from random import seed, randint as ri, sample
seed(11)
print(random.random(), r.random())
seed(11)
print(ri(1, 6), ri(1, 6), sample([1, 2, 3, 4], 2))
seed(11)
print(ri(1, 6), ri(1, 6))
