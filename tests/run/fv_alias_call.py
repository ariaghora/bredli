# a function name assigned to another name, called through both
def double(x: int) -> int:
    return x * 2


f = double
print(f(4))
g = f
print(g(5), double(6), f(f(1)))
