# expect-error: builtin name and builtins cannot be shadowed
def enumerate(xs: list[int]) -> int:
    return len(xs)
