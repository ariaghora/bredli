def g(x, y=2, z=3):
    return (x, y, z)


print(g(1))
print(g(1, z=9))
print(g(z=1, x=0))
print(g(1, 2, z=4))
print(g(y="s", x=1.5))
print(g(x=[1], z=None))


def scale(v, by=2):
    return v * by


print(scale(3), scale(3, by=3), scale("ab", by=2), scale(by=3, v=1.5))


class Box:
    def __init__(self, w, h=1):
        self.w = w
        self.h = h

    def area(self, k=1):
        return self.w * self.h * k


b = Box(h=3, w=2)
print(b.area(), b.area(k=2), Box(5).area(k=3))
