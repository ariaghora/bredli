# functions read a module-level variable that is widened at module level; the call sees the current type
level = 1
level = "high"


def show() -> str:
    return str(level) + "/" + type(level).__name__


def bump() -> int:
    return len(level) + 1


print(show(), bump())
level = [1, 2, 3]
print(show(), bump())
level = None
print(show())
level = 2.5
print(show())
