# expect-error: cannot delete 'f': it is a function
def f() -> int:
    return 1


del f
