# a list field: methods mutate it, and a list passed in is shared with the caller
class Stack:
    def __init__(self, items: list[int]) -> None:
        self.items = items
        self.pushes = 0

    def push(self, x: int) -> None:
        self.items.append(x)
        self.pushes += 1

    def size(self) -> int:
        return len(self.items)

    def top(self) -> int:
        return self.items[-1]


lst = [1, 2]
s = Stack(lst)
s.push(3)
s.push(4)
print(s.size(), s.top(), s.pushes)
print(lst)
lst.append(99)
print(s.top(), s.size())
empty = Stack([])
empty.push(7)
print(empty.items, empty.size())
