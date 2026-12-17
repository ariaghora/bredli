class P:
    def __init__(self):
        self.a = 1
        self.b = 2


p = P()
n = 'a'
delattr(p, n)
print(hasattr(p, 'a'), p.b)
try:
    delattr(p, n)
except AttributeError as e:
    print(e)
setattr(p, n, 7)
print(p.a)
