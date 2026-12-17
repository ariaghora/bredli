# expect-error: cannot delete 'g' in a function: it is a module variable
g = 1


def f() -> int:
    del g
    return 1


print(f())
