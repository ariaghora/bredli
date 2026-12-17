def a():
    return 'a'


def b():
    return 'b'


def c():
    return 'c'


def show():
    return a() + b() + c()


name = ''
print(show())
for name in ['a', 'c']:
    globals()[name] = lambda: name.upper()
print(show())
globals()['b'] = a
print(show())
