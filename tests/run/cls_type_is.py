# type(x) is C for an instance of a user class.
class P:
    pass


class Q(P):
    pass


def kind(x: object) -> str:
    if type(x) is int:
        return "int"
    if type(x) is str:
        return "str"
    if type(x) is P:
        return "P"
    if type(x) is Q:
        return "Q"
    return type(x).__name__


print(kind(1), kind("s"), kind(P()), kind(Q()), kind([1]), kind(None), kind(2.5), kind(True))
p = P()
q = Q()
r = p
print(p is r, p is q, p is not q, q is not None)
print(type(p) == P, type(q) == P, type(q) is type(Q()), type(p) is not type(q))
print(isinstance(q, P), isinstance(p, Q), isinstance(q, (int, P)))
print(P.__name__, Q.__bases__[0].__name__, q.__class__ is Q)
print(issubclass(Q, P), issubclass(P, Q), issubclass(bool, int))
