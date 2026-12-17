def show(d):
    print(d, list(d.keys()))


a = {'a': 1, 'b': 2}
b = {'b': 3, 'c': 4}
show({**a, **b})
show({**b, **a})
show({**a, 'x': 9, **b, 'a': 7})
show({'z': 0, **a, 'z': 5})
show({**a, 'b': 20})
show({'b': 20, **a})
show({**{}})
show({**a, **{}, **a})
show({**a,})
show({1: 'int', **{1.0: 'float', True: 'bool'}, 2: 'two'})
c = {**a}
c['q'] = 1
show(a)
show(c)
e = {**a, 'k': [1, 2], **{'v': (3, 4)}}
show(e)


class Obj:
    def __init__(self):
        self.keywords = {'p': 1, 'q': 2}


o = Obj()
keywords = {'q': 5, 'r': 6}
keywords = {**o.keywords, **keywords}
show(keywords)


def merge(x, y, **kw):
    return {**x, **y, **kw}


show(merge({'a': 1}, {'b': 2}, c=3, a=4))
n = 3
show({**a, n: n * 2, **{n + 1: n}})
print({**a, 'sum': sum(a.values())})


def side(tag, log, value):
    log.append(tag)
    return value


log = []
r = {**side('1', log, a), side('2', log, 'k'): side('3', log, 1), **side('4', log, b)}
print(r, log)
m = {'a': 1}
r = {**m, 'k': m.pop('a')}
print(r, m)
mm = {'a': 1}
r = {'k': mm.pop('a'), **mm}
print(r, mm)
