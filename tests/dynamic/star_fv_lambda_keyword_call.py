f = lambda x: x
print(f(x=1))
g = lambda x, y=2: (x, y)
print(g(1), g(1, y=5), g(y=3, x=0), g(*[7, 8]), g(**{"x": 1}))
h = f
print(h(x=9))
try:
    f(z=1)
except TypeError as e:
    print(e)
try:
    f(1, x=1)
except TypeError as e:
    print(e)
