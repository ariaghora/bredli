# instances stored in a list: loops, indexing, append, comprehensions, updates through the list
class Item:
    def __init__(self, name: str, qty: int) -> None:
        self.name = name
        self.qty = qty

    def label(self) -> str:
        return self.name + " x" + str(self.qty)


items: list[Item] = [Item("pen", 3), Item("ink", 1), Item("pad", 12)]
for it in items:
    print(it.label())
total = 0
for it in items:
    total += it.qty
print(total)
items.append(Item("cap", 5))
print(len(items), items[3].name, items[-1].qty)
items[0].qty = 100
print(items[0].label())
print([i.qty for i in items])
print(sum(i.qty for i in items))
