# TypeError: f() takes 1 positional argument but 2 were given (was a compile error before keyword arguments)
def f(a: int) -> int:
    return a


print(f(1, 2))
