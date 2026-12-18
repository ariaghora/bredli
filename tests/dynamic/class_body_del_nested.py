def f():
    class A:
        x = 1
        if True:
            del x

    return A


print(hasattr(f(), 'x'))
