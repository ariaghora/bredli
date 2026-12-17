# P3: Values of unknown static type (the items of an unannotated dict and list, the result of a function without annotations)
# stored into slots declared with a plain type. Every item has the declared type at run time, so CPython and the binary agree.
# (mypy --strict rejects the unannotated reads, hence tests/dynamic.)
class Pt:
    def __init__(self, x: int) -> None:
        self.x = x


def ident(v):
    return v


def want(a: int, b: float, c: str, d: bool, e: Pt, g: list, h: dict, t: tuple) -> str:
    return str(a + 1) + str(b * 2) + c + str(not d) + str(e.x) + str(len(g)) + str(len(h)) + str(t[0])


def ret_int(d: dict) -> int:
    return d['i']


def ret_pt(d: dict) -> Pt:
    return d['p']


def ret_list(d: dict) -> list:
    return d['l']


mixed = {'i': 3, 'f': 2, 's': 'str', 'b': True, 'p': Pt(9), 'l': [1, 2], 'd': {'k': 1}, 't': (5, 6), 'n': None}
i: int = mixed['i']
f: float = mixed['f']
f2: float = mixed['i']
s: str = mixed['s']
b: bool = mixed['b']
j: int = mixed['b']
p: Pt = mixed['p']
l: list = mixed['l']
d: dict = mixed['d']
t: tuple = mixed['t']
n: None = mixed['n']
print(i + 1, f * 2, f2 * 2, s + '!', not b, j + 1, p.x, l, d, t, n)
print(want(mixed['i'], mixed['f'], mixed['s'], mixed['b'], mixed['p'], mixed['l'], mixed['d'], mixed['t']))
print(ret_int(mixed), ret_pt(mixed).x, ret_list(mixed))
u: int = ident(4)
w: str = ident('w')
x: Pt = ident(Pt(2))
print(u, w, x.x)
i = mixed['i']
s = mixed['s']
p = mixed['p']
print(i, s, p.x)
