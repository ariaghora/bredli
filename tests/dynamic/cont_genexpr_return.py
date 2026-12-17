def f(xs: list[int]) -> int:
    return (x for x in xs)


print(list(f([1, 2])))
