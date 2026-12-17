# delete inside methods, through self, an unannotated parameter and a computed name
class A:
    def __init__(self) -> None:
        self.a = 1
        self.b = 2

    def kill(self) -> None:
        del self.a

    def kill_named(self, n: str) -> None:
        delattr(self, n)

    def get(self) -> int:
        return self.a

def zap(o) -> None:
    del o.b

x = A()
x.kill()
print(hasattr(x, 'a'), hasattr(x, 'b'))
zap(x)
print(hasattr(x, 'b'))
x.a = 3
print(x.get())
x.kill_named('a')
print(hasattr(x, 'a'))
