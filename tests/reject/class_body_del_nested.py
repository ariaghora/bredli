# expect-error: `del` of a class-body name is only supported at the top of the class body
def f():
    class A:
        x = 1
        if True:
            del x

    return A


print(hasattr(f(), 'x'))
