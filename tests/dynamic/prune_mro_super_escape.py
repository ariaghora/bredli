class Base:
    def __init__(self, name: str) -> None:
        self.name = name

    def greet(self) -> str:
        return "base:" + self.name

    def ping(self, x: int) -> int:
        return x + 1

    def unused_base(self) -> int:
        return -1


class Mid(Base):
    def greet(self) -> str:
        return "mid->" + super().greet()

    def unused_mid(self) -> int:
        return -2


class Leaf(Mid):
    def greet(self) -> str:
        return "leaf->" + super().greet()

    def pong(self, x: int) -> int:
        return super(Mid, self).ping(x) * 10

    def unused_leaf(self) -> int:
        return -3


items = [Base("a"), Mid("b"), Leaf("c")]
for it in items:
    print(it.greet())

lf = Leaf("z")
print(lf.pong(4))

# Escaped bound methods in list and dict
cbs = [lf.ping, lf.pong]
print(cbs[0](5), cbs[1](5))
dispatch = {"g": lf.greet}
print(dispatch["g"]())
