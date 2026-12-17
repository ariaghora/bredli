def gen():
    try:
        x = yield 1
        print('got', x)
        y = yield 2
        print('got', y)
    except ValueError as e:
        print('caught', e)
        return 99
    finally:
        print('fin')
    return 7

g = gen()
print(next(g))
print(g.send('a'))
try:
    g.throw(ValueError('boom'))
except StopIteration as e:
    print('thr stop', e.value)
try:
    next(g)
except StopIteration as e:
    print('stop', e.value)
print(next(g, 'dflt'))
try:
    next(g)
except StopIteration:
    print('exhausted')

def g2():
    try:
        yield 1
    except GeneratorExit:
        print('exit')
        raise
h = g2()
next(h)
h.close()
h.close()
try:
    next(h)
except StopIteration:
    print('closed ok')

def g3():
    yield 1
    raise StopIteration(5)
try:
    for v in g3():
        print(v)
except RuntimeError as e:
    print('RT', e)

k = gen()
try:
    k.send(1)
except TypeError as e:
    print(e)

it = iter([1, 2])
print(next(it), next(it), next(it, None))
print(list(iter(gen())))
