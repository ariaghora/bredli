xs = [1, 2, 3]
print(*xs)
print(*xs, sep='-')
print(0, *xs, 4, end='!\n')
print(*[])
print(*'ab', *(1.5, None, True), *{'k': 1}, sep=',')
print(*{1: 2}.items())
print(*[], sep='x', end='')
print()


def show(*args):
    print(*args, sep=' | ')
    print('n =', *args)


show(1, 'a', [2])
show()
try:
    print(*5)
except TypeError as e:
    print(e)
log = []


def tag(t):
    log.append(t)
    return [t]


print(*tag('a'), *tag('b'), sep=str(len(log)))
print(log)
