class A:
    def __init__(self) -> None:
        self.a = 1

xs = [A(), 3]
delattr(xs[0], 'a')
print('first')
delattr(xs[1], 'real')
print('second')
