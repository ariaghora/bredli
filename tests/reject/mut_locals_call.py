# expect-error: the builtin 'locals'
def f() -> int:
    total = 3
    return len(locals()) + total


print(f())
