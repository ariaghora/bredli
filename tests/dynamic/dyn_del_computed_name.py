# delete with a name built at run time reaches every field of every class
class A:
    def __init__(self) -> None:
        self.a = 1
        self.b = 2

class B:
    def __init__(self, k: int) -> None:
        self.q = k
        self.a = k + 1

xs = [A(), B(3)]
parts = ['b', 'q']
for i in range(2):
    delattr(xs[i], parts[i])
print(hasattr(xs[0], 'b'), hasattr(xs[1], 'q'), hasattr(xs[0], 'a'), hasattr(xs[1], 'a'))
name = 'a' + ''
delattr(xs[0], name)
print(hasattr(xs[0], 'a'))
xs[0].b = 4
print(xs[0].b)
