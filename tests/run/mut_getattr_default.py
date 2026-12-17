# item 7 (run-time changes of classes and names): getattr default
class Rec:
    def __init__(self) -> None:
        self.alpha = 1
        self.beta = 'two'


r = Rec()
for n in ['alpha', 'beta', 'gamma']:
    print(n, hasattr(r, n), getattr(r, n, 'missing'))
setattr(r, 'gamma', [1, 2])
for n in ['alpha', 'beta', 'gamma']:
    print(n, hasattr(r, n), getattr(r, n, 'missing'))
print(getattr(r, 'delta', None) is None)
print(getattr(r, 'delta', 0) + 1)
