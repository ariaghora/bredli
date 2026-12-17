# expect-error: dunder attributes are not supported
class Cat:
    def __init__(self) -> None:
        self.n = 1


class Dog:
    def __init__(self) -> None:
        self.n = 2


c = Cat()
c.__class__ = Dog
print(type(c).__name__)
