# deleting an instance field that shadows a class attribute shows the class attribute again
class A:
    def __init__(self) -> None:
        self.a = 1

A.cnt = 5
o = A()
o.cnt = 6
print(o.cnt)
delattr(o, 'cnt')
print(o.cnt)
delattr(o, 'a')
print(hasattr(o, 'a'))
xs = [o]
nm = 'c' + 'nt'
print(hasattr(xs[0], nm))
