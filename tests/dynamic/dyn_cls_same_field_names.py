# two classes use the same field names with different value types
class A:
    def __init__(self):
        self.v = 1
        self.name = "a"


class B:
    def __init__(self):
        self.v = [1, 2]
        self.name = None


x = A()
y = B()
print(x.v, x.name, y.v, y.name)
x.v += 41
y.v.append(3)
print(x.v, y.v)
for o in [x, y]:
    print(o.v, o.name)
