# TypeError: f() missing 2 required positional arguments: 'a' and 'c'
def f(a: int, b: int, c: int) -> int:
    return a + b + c


print("before")
print(f(b=1))
print("after")
