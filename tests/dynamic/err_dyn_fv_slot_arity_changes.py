# TypeError: step() missing 1 required positional argument: 'b' (the caller sees the replacement)
def run():
    return step(1)


def step(a):
    return a + 1


print(run())


def step(a, b):
    return a + b


print(run())
