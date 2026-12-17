# dict |= x on a dict whose type the checker knows is the same in-place dict.update as for an unknown type
def ior(d):
    d |= 1


def merge(d, e):
    d |= e


a = {1: 2}
b = a
merge(a, {3: 4})
print(a, b)
try:
    ior(a)
except TypeError as e:
    print(type(e).__name__ + ": " + str(e))
print(b)
