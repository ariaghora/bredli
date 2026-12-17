class Vec:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return "Vec(" + str(self.x) + ", " + str(self.y) + ")"

    def __eq__(self, other):
        if not isinstance(other, Vec):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        return self.x * 31 + self.y

    def __lt__(self, other):
        return self.x < other.x

    def __le__(self, other):
        return self.x <= other.x

    def __add__(self, other):
        return Vec(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vec(self.x - other.x, self.y - other.y)

    def __mul__(self, k):
        return Vec(self.x * k, self.y * k)

    def __rmul__(self, k):
        return Vec(self.x * k, self.y * k)

    def __neg__(self):
        return Vec(-self.x, -self.y)

    def __bool__(self):
        return self.x != 0 or self.y != 0

    def __len__(self):
        return 2

    def __getitem__(self, i):
        if i == 0:
            return self.x
        if i == 1:
            return self.y
        raise IndexError("index out of range")

    def __contains__(self, v):
        return v == self.x or v == self.y


class Counter:
    def __init__(self, n):
        self.n = n
        self.i = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.i >= self.n:
            raise StopIteration
        self.i += 1
        return self.i


class Box:
    def __init__(self, items):
        self.items = items

    def __setitem__(self, i, v):
        self.items[i] = v

    def __getitem__(self, i):
        return self.items[i]

    def __str__(self):
        return "Box" + str(self.items)


a = Vec(1, 2)
b = Vec(1, 2)
c = Vec(3, 4)
print(a == b, a != c, a == 5, a < c, c < a, c > a, a <= b, c >= a)
print(a + c, a - c, a * 3, 3 * a, -a)
print(len(a), bool(a), bool(Vec(0, 0)), a[0], a[1], 2 in a, 7 in a)
print(a.__hash__(), [a, c])
print(list(Counter(3)), sum(Counter(4)))
for v in Counter(2):
    print("it", v)
bx = Box([1, 2, 3])
bx[1] = 20
print(bx[1], bx, str(bx))
try:
    print(a[5])
except IndexError as e:
    print("IndexError", e)
print(sorted([c, a, Vec(2, 0)]))
print(min(c, a), max(c, a))
