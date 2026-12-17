# expect-error: module function 'sqrt' cannot be used as a value
from math import sqrt
f = sqrt
print(f(4))
