# expect-error: Optional
def f(x: Optional[int]) -> int:
    return 1


print(f(None))
