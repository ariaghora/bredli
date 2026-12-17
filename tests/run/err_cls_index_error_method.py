# IndexError raised inside a method on a list field
class Bag:
    def __init__(self, items: list[int]) -> None:
        self.items = items

    def at(self, i: int) -> int:
        return self.items[i]


bag = Bag([10, 20, 30])
print(bag.at(0), bag.at(-1))
print(bag.at(3))
