# item 7 (run-time changes of classes and names): delattr computed
class Rec:
    def __init__(self) -> None:
        self.x = 1
        self.y = 2
        self.z = 3


r = Rec()
for n in ['x', 'z']:
    delattr(r, n)
    print(n, hasattr(r, n))
print(hasattr(r, 'y'), r.y)
setattr(r, 'x', 5)
print(r.x)
key = 'y'
delattr(r, key)
print(hasattr(r, key), hasattr(r, 'x'), hasattr(r, 'z'))
