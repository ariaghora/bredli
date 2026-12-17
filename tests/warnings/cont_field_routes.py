# Class-level and inferred annotation fields: a wrong element appended through a field warns against the field.
# warning: 9: Box.items is declared list[int] at line 5, but str is appended here [-Wannotation]
# warning: 20: Pair.items is list[int] (from parameter 'items: list[int]' at line 15), but str is appended here [-Wannotation]
class Box:
    items: list[int]

b = Box()
b.items = [1]
b.items.append("a")
print(b.items)
y: int = b.items[1]
print(y)

class Pair:
    def __init__(self, items: list[int]) -> None:
        self.items = items

ps: list[int] = [1]
p = Pair(ps)
p.items.append("b")
print(ps, p.items)
z: int = ps[1]
print(z)
