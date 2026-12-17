async def f() -> int:
    return 1


def drive(c):
    try:
        c.send(None)
    except StopIteration as e:
        return e.value


print(drive(f()))
c = f()
print(type(c).__name__)
c.close()
