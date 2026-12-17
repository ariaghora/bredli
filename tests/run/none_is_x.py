# None is x and None is not x: variables of every type and a -> None call
def nothing(name: str) -> None:
    print('call', name)


n: int = 3
f: float = 1.5
b: bool = True
s: str = 'a'
g: float = 1
h: int = True
print(None is n, None is not n)
print(None is f, None is not f)
print(None is b, None is not b)
print(None is s, None is not s)
print(None is g, None is not g)
print(None is h, None is not h)
print(None is None, None is not None)
print(None is nothing('one'))  # type: ignore[func-returns-value]
print(None is not nothing('two'))  # type: ignore[func-returns-value]
r: bool = None is nothing('three')  # type: ignore[func-returns-value]
print(r)
if None is nothing('four'):  # type: ignore[func-returns-value]
    print('taken')
if None is not nothing('five'):  # type: ignore[func-returns-value]
    print('not taken')
else:
    print('else')
while None is not n and n < 6:
    n += 1
print(n)
print(None is n or n > 100, None is not n and n > 100)
