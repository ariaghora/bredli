# TypeError: h() missing 1 required keyword-only argument: 'b'
def h(a: int, *, b: int, c: int = 3) -> int:
    return a + b + c


print(h(1, b=1))
print(h(1))
