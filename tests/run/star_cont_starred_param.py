# A starred parameter collected into a tuple.
def f(*args: int) -> int:
    return len(args) + sum(args)


print(f(1))
print(f())
print(f(1, 2, 3))
xs = [4, 5]
print(f(*xs))
print(f(0, *xs, 6))
