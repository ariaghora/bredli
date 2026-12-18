# Imports inside class bodies (replaces old reject tests).
class A:
    from operator import add, mul as product
    res = add(2, 3)
    prod = product(4, 5)

print(A.res, A.prod, A.add(10, 20), A.product(3, 7))

def make_cls():
    class B:
        import sys
        import operator as op
        major = sys.version_info[0]
        val = op.sub(10, 4)
    return B

B = make_cls()
print(B.major, B.val, B.op.add(1, 2))
