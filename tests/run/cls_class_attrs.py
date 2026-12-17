# Class attributes: reading, shadowing by instances and updating through the class.
class Base:
    count = 0
    label = "base"

    def __init__(self, v: int) -> None:
        self.v = v
        Base.count += 1

    def get(self) -> int:
        return self.v

    def kind(self) -> str:
        return self.label


class Mid(Base):
    label = "mid"


class Leaf(Mid):
    def get(self) -> int:
        return super().get() * 2


b = Base(1)
m = Mid(2)
leaf = Leaf(3)
print(b.get(), m.get(), leaf.get())
print(b.kind(), m.kind(), leaf.kind())
print(Base.count, Mid.count, Leaf.label)
m.label = "mine"
print(m.kind(), Mid.label, leaf.kind())
Mid.label = "changed"
print(m.kind(), leaf.kind(), Base.label)
Base.count = 100
print(Leaf.count, leaf.count)
leaf.count = 5
print(leaf.count, Base.count)
