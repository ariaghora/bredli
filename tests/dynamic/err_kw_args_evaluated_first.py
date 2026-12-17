# TypeError: f() got an unexpected keyword argument 'z' (the arguments are evaluated before the call fails)
def f(a: int) -> int:
    return a


def show(v: int) -> int:
    print("eval", v)
    return v


print(f(show(1), z=show(2)))
