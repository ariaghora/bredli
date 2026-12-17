# `a is b` where an operand may hold an int, float, str or tuple is decided only against a literal that CPython always caches (an int from
# -5 to 1024, '' and ()); objects, singletons and different types follow CPython, and the same variable is itself.
class Box:
    def meth(self):
        return 1


def func_one():
    return 1


b1 = Box()
b2 = Box()
L1 = [1]
L2 = [1]
D1 = {1: 2}
S1 = {3}
vals = [1, 5, 1024, 1025, -5, -6, 0, "a", "", (), (1, 2), None, True, False, 1.0, 5.0, L1, L2, D1, S1, b1, b2, Box, int, func_one]
for i in range(len(vals)):
    v = vals[i]
    print(i, v is 5, v is 1024, v is -5, v is 0, v is "", v is (), v is None, v is True, v is False)
    print(i, v is not 5, v is not "", v is not (), v is not None, v is not True, v is not False)
    print(i, v is L1, v is L2, v is D1, v is S1, v is b1, v is b2, v is Box, v is not b1, v is int, v is func_one)
    print(i, 5 is v, "" is v, () is v, None is v, True is v, L1 is v, b1 is v)
