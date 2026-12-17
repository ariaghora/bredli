# expect-error: builtins cannot be shadowed
def all(xs: list[int]) -> bool:
    return len(xs) > 0


print(all([1]))
