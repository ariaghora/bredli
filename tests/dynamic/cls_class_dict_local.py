def f():
    class L:
        v = 1

        def __init__(self, q):
            self.q = q
            self.p = q

    return L


K = f()
print(list(K.__dict__), K.__dict__['__static_attributes__'])
k = K(3)
print(k.__dict__, K.__qualname__)


class E(Exception):
    def __init__(self):
        self.info = 1


print(list(E.__dict__))
