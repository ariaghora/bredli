# Names bound in a class body and read later in the same body (CPython's class-namespace scoping).
LIMIT = 100
SCALE = 7


class Base:
    LIMIT = 10
    DOUBLE = LIMIT * 2
    NAMES = [LIMIT, DOUBLE]
    LOOKUP = {LIMIT: DOUBLE}
    SQUARES = [i * i for i in range(LIMIT // 5)]
    PAIR = (LIMIT, DOUBLE) if LIMIT > 5 else None
    FLAG = LIMIT > 3 and DOUBLE > 3
    TEXT = str(LIMIT) + "/" + str(DOUBLE)
    INDEXED = NAMES[0] + NAMES[-1]
    # SCALE is not bound by the class body before this line: the module-level SCALE is read
    SCALED = SCALE * 2
    SCALE = 3
    # a lambda body and a comprehension element look at the module, not at the class body
    GLOBAL_LIMIT = lambda self: LIMIT
    FROM_COMP = [LIMIT for _ in range(2)]

    def helper(self, n):
        # a method does not see the class body names either
        return n + LIMIT

    alias = helper
    other = alias
    a1 = a2 = LIMIT + 1
    counter = 1
    counter += 4
    counter *= 3


b = Base()
print(Base.LIMIT, Base.DOUBLE, Base.NAMES, Base.LOOKUP, Base.SQUARES)
print(Base.PAIR, Base.FLAG, Base.TEXT, Base.INDEXED, Base.SCALED, Base.SCALE)
print(b.GLOBAL_LIMIT(), Base.FROM_COMP)
print(b.alias(5), b.other(1), b.helper(2))
print(Base.a1, Base.a2, Base.counter)


class Derived(Base):
    LIMIT = 2
    TRIPLE = LIMIT * 3
    helper2 = Base.helper


d = Derived()
print(Derived.LIMIT, Derived.TRIPLE, d.helper2(1), d.DOUBLE)
