def f():
    class A:
        (y := 10)
        z = y + 1

    return A


print(f().z)
