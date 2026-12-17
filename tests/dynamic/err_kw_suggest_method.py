# TypeError of a method call: the keyword suggestion also offers `self`, as python3 does
class Box:
    def put(self, item: int, *, count: int = 1) -> int:
        return item * count


b = Box()
print(b.put(2, count=3))
print(b.put(2, cnt=3))
print("unreachable")
