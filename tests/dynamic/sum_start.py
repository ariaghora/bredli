print("pos-int:", sum([1, 2, 3], 10))
print("pos-gen:", sum((x for x in range(4)), 100))
print("kw-start:", sum([1, 2, 3], start=20))
print("kw-gen:", sum((x * 2 for x in range(3)), start=5))
print("float-start:", sum([1, 2], 0.5))
print("empty-start:", sum([], 99))
print("list-concat:", sum([[1, 2], [3], [4, 5]], []))
print("tuple-concat:", sum([(1,), (2, 3)], (0,)))


class Box:
    def __init__(self, v: int) -> None:
        self.v = v

    def __add__(self, other: object) -> object:
        if isinstance(other, Box):
            return Box(self.v + other.v)
        return NotImplemented


res = sum([Box(10), Box(20), Box(5)], Box(1))
print("custom:", res.v)

for label, start in [("str", ""), ("bytes", b""), ("bytearray", bytearray())]:
    try:
        _ = sum([], start)
    except TypeError as e:
        print(label, e)
