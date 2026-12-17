# conditional expressions evaluate only the chosen branch, test first
def t(name: str, v: int) -> int:
    print('eval', name)
    return v


def s(name: str, v: str) -> str:
    print('eval', name)
    return v


print(t('a', 1) if t('c1', 1) else t('b', 2))
print(t('a', 1) if t('c2', 0) else t('b', 2))
print(s('x', 'X') if t('c3', 5) > 3 else s('y', 'Y'))
print(t('p', 1) if t('q', 0) else t('r', 2) if t('u', 1) else t('v', 3))
print(t('p', 1) if t('q', 0) else t('r', 2) if t('u', 0) else t('v', 3))
print((t('l', 1) if t('m', 1) else t('n', 2)) + (t('o', 10) if t('w', 0) else t('z', 20)))
x: int = t('init', 3) if t('cc', 0) or t('dd', 1) else t('no', 4)
print(x)
y: int = t('k1', 0) or t('k2', 5) if t('k3', 1) else t('k4', 6)
print(y)
