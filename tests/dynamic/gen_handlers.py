def a():
    try:
        raise ValueError('v')
    except ValueError as e:
        print('h1', e)
        x = yield 1
        print('x', x)
        try:
            raise KeyError('k')
        except KeyError:
            yield 2
        raise
    finally:
        print('fin a')
        yield 3
        print('fin a 2')

g = a()
print(next(g))
print(g.send('s'))
print(next(g))
try:
    next(g)
except ValueError as e:
    print('out', e)

def b():
    for i in range(3):
        try:
            if i == 1:
                continue
            yield i
        finally:
            yield -i
    return 'done'
print(list(b()))

def c():
    try:
        yield 1
    finally:
        yield 'cleanup'
h = c()
print(next(h))
try:
    h.close()
except RuntimeError as e:
    print(e)

def d():
    try:
        return 5
    finally:
        yield 'f'
z = d()
print(next(z))
try:
    next(z)
except StopIteration as e:
    print('ret', e.value)
