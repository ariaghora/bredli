# chains with is None / is not None, mixed with == and <; middle calls run once
def nothing(name: str) -> None:
    print('call', name)


def val(name: str, v: int) -> int:
    print('eval', name)
    return v


n: int = 5
m: int = 7
s: str = 'a'
k: int = 9
print(None is None is None)
print(None is None is not None)
print(None is not None is None)
print(None is not None is not None)
print(n is None is None)
print(n is not None is None)
print(n is not None is not None)
print(s is None is None)
print(s is not None is None)
print(0 < n is not None)
print(n < m is not None)
print(m < n is not None)
print(n is not None == n)
print(n is None == n)
print(n == m is not None)
print(n == n is not None)
print(n < m < k is not None)
print('--- middle calls')
print(val('a', 1) < val('b', 2) is not None)
print(val('a', 2) < val('b', 1) is not None)
print(val('a', 3) is not None == val('b', 3))
print(val('a', 3) is None == val('b', 3))
print(val('a', 3) == val('b', 3) is not None)
print(val('a', 3) == val('b', 4) is not None)
print('--- None calls')
print(None is nothing('one') is None)  # type: ignore[func-returns-value]
print(None is not nothing('two') is None)  # type: ignore[func-returns-value]
print(nothing('three') is None is None)  # type: ignore[func-returns-value]
print(nothing('four') is not None is None)  # type: ignore[func-returns-value]
if None is nothing('five') is None:  # type: ignore[func-returns-value]
    print('taken')
