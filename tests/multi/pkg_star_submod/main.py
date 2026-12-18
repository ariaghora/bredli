import mypkg
from mypkg.sub_b import *

print(mypkg.alpha, mypkg.beta, mypkg.gamma, mypkg.delta)
print(mypkg.__all__)
print(mypkg.get_private())
print(gamma, delta)
print('not_exported' in globals())
