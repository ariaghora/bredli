# a class that also has computed-name setattr (by-name storage) deletes its fields too
class A:
    def __init__(self) -> None:
        self.a = 1
        self.b = 2

o = A()
keys = ['a', 'new1', 'b']
setattr(o, keys[1], 10)
for k in keys:
    delattr(o, k)
print(hasattr(o, 'a'), hasattr(o, 'b'), hasattr(o, 'new1'))
setattr(o, keys[0], 3)
print(o.a)
