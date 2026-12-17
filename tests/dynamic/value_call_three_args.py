# A call of a function value with three arguments works in a program where `type` cannot reach a value: type(1) of a plain int is not the metaclass
def call3(f, a, b, c):
    return f(a, b, c)


def add3(a, b, c):
    return a + b + c


print(call3(add3, 1, 2, 3))
fs = [add3, add3]
print(fs[0]("a", "b", "c"))
print(type(1).__name__, type("s").__name__)
