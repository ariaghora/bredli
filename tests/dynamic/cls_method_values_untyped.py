class A:
    def f(self, k):
        return k + 1


a = A()
print(A.f(a, 1))
g = A().f
print(g(2))
print([m(1) for m in [A().f, A().f]])
