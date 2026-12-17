# the outermost iterable raises when the generator is created: nothing is produced
def src() -> list[int]:
    print("src")
    return [1, 2][5:6][0:1] + [[1][3]]


def g(x: int) -> int:
    print("visit", x)
    return x


print("before")
print(sum(g(x) for x in src()))
