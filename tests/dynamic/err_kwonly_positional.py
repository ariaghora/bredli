# TypeError: k() takes 0 positional arguments but 1 was given
def k(*, b: int) -> int:
    return b


print("before")
print(k(1))
