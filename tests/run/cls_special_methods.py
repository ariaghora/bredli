# Special methods of a class: arithmetic and container protocol.
class Vec:
    scale = 10

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return "Vec(" + str(self.x) + ", " + str(self.y) + ")"

    def __str__(self) -> str:
        return "<" + str(self.x) + "," + str(self.y) + ">"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vec):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return self.x * 31 + self.y

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Vec):
            return NotImplemented
        return self.x < other.x

    def __add__(self, other: Vec) -> Vec:
        return Vec(self.x + other.x, self.y + other.y)

    def __radd__(self, other: int) -> Vec:
        return Vec(self.x + other, self.y + other)

    def __neg__(self) -> Vec:
        return Vec(-self.x, -self.y)

    def __len__(self) -> int:
        return 2

    def __bool__(self) -> bool:
        return self.x != 0 or self.y != 0

    def __getitem__(self, i: int) -> int:
        if i == 0:
            return self.x
        if i == 1:
            return self.y
        raise IndexError("bad index")

    def __contains__(self, v: object) -> bool:
        return v == self.x or v == self.y

    def __call__(self, k: int) -> Vec:
        return Vec(self.x * k, self.y * k)


class Counter:
    def __init__(self, n: int) -> None:
        self.n = n
        self.i = 0

    def __iter__(self) -> Counter:
        return self

    def __next__(self) -> int:
        if self.i >= self.n:
            raise StopIteration
        self.i += 1
        return self.i


a = Vec(1, 2)
b = Vec(1, 2)
c = Vec(3, 4)
print(a, repr(a), [a, c])
print(a == b, a != c, a == 5, a < c, c < a, c > a)
print(a + c, 5 + a, -a)
print(len(a), bool(a), bool(Vec(0, 0)), a[0], a[1])
print(2 in a, 7 in a)
print(a(3))
print({a: 1}[b], Vec.scale, a.scale)
print(sorted([c, a])[0])
for v in Counter(3):
    print(v)
print(sum(Counter(4)))
try:
    a[5]
except IndexError as e:
    print("IndexError", e)
print(a is b, a is a)
