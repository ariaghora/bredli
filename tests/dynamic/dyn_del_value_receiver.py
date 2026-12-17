# delete through a receiver of unknown class: the fields of every class get a present flag
class A:
    def __init__(self) -> None:
        self.a = 1
        self.b = 2

class C:
    def __init__(self) -> None:
        self.a = 5

xs = [A(), C(), 7]
del xs[0].a
delattr(xs[1], 'a')
print(hasattr(xs[0], 'a'), hasattr(xs[0], 'b'), hasattr(xs[1], 'a'))
print(xs[0].b)
xs[0].a = 9
print(xs[0].a)
xs[1].a = 8
for o in xs[:2]:
    delattr(o, 'a')
print(hasattr(xs[0], 'a'), hasattr(xs[1], 'a'))
