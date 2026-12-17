# TypeError: C.__init__() missing 1 required positional argument: 'x'
class C:
    def __init__(self, x: int, y: int = 1) -> None:
        self.x = x
        self.y = y


print(C(x=1).y)
print(C(y=2).y)
