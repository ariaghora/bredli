class A:
    def __init__(self) -> None:
        self.a = 1

xs = [A(), 3]
ns = ['a', 'zz']
delattr(xs[0], ns[0])
print('first')
delattr(xs[0], ns[1])
print('second')
