# short-circuit: the right side is evaluated only when needed
def t(name: str, v: int) -> int:
    print('eval', name)
    return v


print(t('a1', 0) and t('a2', 5))
print(t('b1', 1) and t('b2', 5))
print(t('c1', 0) or t('c2', 5))
print(t('d1', 1) or t('d2', 5))
print(t('e1', 0) or t('e2', 0) or t('e3', 7))
print(t('f1', 1) or t('f2', 0) or t('f3', 7))
print(t('g1', 1) and t('g2', 2) and t('g3', 3))
print(t('h1', 1) and t('h2', 0) and t('h3', 3))
print(t('i1', 0) and t('i2', 1) or t('i3', 2))
print(t('j1', 1) and t('j2', 0) or t('j3', 2))
print(t('k1', 1) and t('k2', 2) or t('k3', 3))
print(t('l1', 5) > 3 or t('l2', 0) > 0)
print(t('m1', 1) > 3 and t('m2', 0) > 0)
print(t('n1', 1) > 3 or t('n2', 0) > 0)
print(not t('o1', 0) and t('o2', 4))
print((t('p1', 0) or t('p2', 0)) and t('p3', 1))
print(t('q1', 0) or (t('q2', 0) and t('q3', 1)))
print(t('r1', 2) if t('r2', 0) else t('r3', 3))
