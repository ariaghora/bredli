log = []


def t(tag, v):
    log.append(tag)
    return v


def f(*a, **k):
    return (a, k)


print(f(1, x=2, *[3, 4]))
print(f(x=2, *[3], y=4))
print(f(x=2, *[3], **{'y': 4}))
print(f(*[1], x=2, *[3]))

print(f(t('a', 1), x=t('b', 2), *[t('c', 3)], y=t('d', 4)))
print(log)
log.clear()


def g(a, b=0, c=0, **k):
    return (a, b, c, k)


print(g(x=t('1', 1), *[t('2', 5)], **{t('3', 'z'): 9}))
print(log)
log.clear()
print(g(*[t('p', 7), t('q', 8)], c=t('r', 1), *[t('s', 9)]))
print(log)

try:
    g(1, a=2, *[3])
except TypeError as e:
    print(e)
try:
    g(*[1], **{'a': 2})
except TypeError as e:
    print(e)

lam = lambda *a, **k: (a, k)
print(lam(x=1, *[2, 3]))


class C:
    def m(self, *a, **k):
        return (a, k)


print(C().m(k=1, *[2]))
