# item 7 (run-time changes of classes and names): read before set (error exit)
class Late:
    def __init__(self) -> None:
        self.a = 1

    def configure(self) -> None:
        self.b = 2


x = Late()
print(x.a)
print(hasattr(x, 'b'))
x.configure()
print(x.b)
y = Late()
print(y.b)
