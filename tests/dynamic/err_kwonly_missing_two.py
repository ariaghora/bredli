# TypeError: k() missing 2 required keyword-only arguments: 'b' and 'c'
def k(*, b: int, c: int) -> int:
    return b + c


print("before")
print(k())
