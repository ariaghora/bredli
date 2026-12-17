def deco(c):
    return c


@deco
class A:
    if (n := 3) > 2:
        m = n * 2
    (y := 10)
    z = y + 1


print(A.n, A.m, A.y, A.z, list(A.__dict__)[2:-4])


class B(metaclass=type):
    k = (j := 4) + 1


print(B.k, B.j)
