# `del` of a variable that a nested function captures: the cell is emptied, a later read raises NameError / UnboundLocalError.
def outer():
    x = 1
    y = 2

    def f():
        return x

    del y
    return f()


print(outer())


def outer2():
    x = 1

    def f():
        return x

    del x
    try:
        return f()
    except NameError as e:
        return str(e)


print(outer2())


def outer3():
    x = 1
    z = 5
    keep = [1, 2]

    def f():
        return x

    del z, x, keep[0]
    try:
        del x
    except UnboundLocalError as e:
        print(e)
    try:
        f()
    except NameError as e:
        print(e)
    x = 7
    print(f(), keep)


outer3()


def counter():
    n = 0

    def reset():
        nonlocal n
        del n

    def get():
        return n

    reset()
    try:
        get()
    except NameError as e:
        print(e)
    try:
        reset()
    except NameError as e:
        print(e)


counter()


# the case of the old tests/reject/fv_del_captured.py (the error is caught here)
def old():
    x = 1

    def inner():
        return x

    del x
    return inner


try:
    print(old()())
except NameError as e:
    print(e)
