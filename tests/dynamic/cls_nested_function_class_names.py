class Plain:
    pass


def outer():
    class Inner:
        def method(self):
            return 1

    return Inner


print(Plain.__name__, Plain.__qualname__, Plain.__module__)
print(outer().__qualname__, outer().method.__qualname__)
print(type(Plain).__name__, Plain.__class__ is type)
