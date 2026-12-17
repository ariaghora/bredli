# *args in an __init__ method.
class Bag:
    def __init__(self, *items: int) -> None:
        self.items = items

    def total(self) -> int:
        return sum(self.items)


print(Bag().items, Bag(1).items, Bag(1, 2, 3).items)
print(Bag(4, 5).total())
nums = [7, 8, 9]
print(Bag(*nums).items)
print(Bag(*nums, 10).total())
