# expect-error: reads the class-body name 'LIMIT'
LIMIT = 100


class A:
    LIMIT = 10

    def f(self, n=LIMIT + 1):
        return n


print(A().f())
