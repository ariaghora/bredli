class P:
    def __init__(self, v):
        self.v = v

    def get(self):
        return self.v


x = P(1)
print(type(x).__name__, x.get())
x = [x, P('s')]
print(type(x).__name__, x[0].get(), x[1].get())
x = {'p': x[1], 'q': P([1, 2])}
print(type(x).__name__, x['p'].get(), x['q'].get())
x = x['q']
print(isinstance(x, P), x.get())
x = x.get()
print(type(x).__name__, x)
