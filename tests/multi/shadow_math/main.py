# multi-file: a user math.py in the script directory shadows the builtin math module
import math
from math import sqrt
print(math.value, math.sqrt(4), sqrt(9))
