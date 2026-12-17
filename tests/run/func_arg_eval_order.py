# arguments evaluate left to right, each exactly once, before the call
def t(name: str, v: int) -> int:
    print('eval', name)
    return v


def f3(a: int, b: int, c: int) -> int:
    print('in f3')
    return a * 100 + b * 10 + c


def twice(x: int) -> int:
    return x + x


print(f3(t('a', 1), t('b', 2), t('c', 3)))
print(twice(t('once', 5)))
print(t('p', 1), t('q', 2), t('r', 3))
print(t('x', 1) + t('y', 2) * t('z', 3))
print(t('l', 1) - t('m', 2) - t('n', 3))
print(f3(f3(1, 2, 3) % 7, t('mid', 2), 3))
print(t('s', 5) if t('cond', 1) else t('other', 9))
print(t('c1', 1) < t('c2', 2) < t('c3', 3))
