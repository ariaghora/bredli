# is None / is not None: None itself, None-returning calls (run once), values that are never None
def tick(label: str) -> None:
    print('tick', label)


def nothing() -> None:
    pass


def positive(k: int) -> bool:
    return k is not None and k > 0


def blank(t: str) -> str:
    return 'none' if t is None else 'str:' + t


print(None is None, None is not None)
print(tick('a') is None)  # type: ignore[func-returns-value]
print(tick('b') is not None)  # type: ignore[func-returns-value]
print(nothing() is None)  # type: ignore[func-returns-value]
done: bool = tick('c') is None  # type: ignore[func-returns-value]
print(done)
if tick('d') is None:  # type: ignore[func-returns-value]
    print('d was None')
nv: None = None
print(nv is None, nv is not None)
n: int = 0
s: str = ''
f: float = 0.0
b: bool = False
print(n is None, s is None, f is None, b is None)
print(n is not None, s is not None, f is not None, b is not None)
print(positive(3), positive(-3), positive(0))
print(blank(''), blank('x'))
print(str(None is None), str(n is None))
