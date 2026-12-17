# TypeError: h() takes 1 positional argument but 2 positional arguments (and 1 keyword-only argument) were given
def h(a: int, *, b: int) -> int:
    return a + b


print("before")
print(h(1, 2, b=3))
