# a slice of a dict is a KeyError (a slice is a hashable key); the load used to stop the emitter with an internal error. The text of the key is not compared: canopy has no slice objects (docs/GAPS.md)
d = {1: 2}
try:
    print(d[0:1])
except KeyError as e:
    print(type(e).__name__, len(e.args))
try:
    print(d[:])
except KeyError as e:
    print(type(e).__name__, len(e.args))
try:
    del d[0:1]
except KeyError as e:
    print(type(e).__name__, len(e.args))
print(d)
