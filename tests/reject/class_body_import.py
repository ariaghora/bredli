# expect-error: an import in a class body is not supported
def f():
    class A:
        import math

        r = math.sqrt(16)

    return A


print(f().r)
