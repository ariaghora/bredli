def t(fmt: str, x: list[int], y: int, z: int) -> None:
    try:
        print(repr(fmt), repr(fmt.format(x, y, z)))
    except BaseException as e:
        print(repr(fmt), type(e).__name__, e)


def u(fmt: str, v: object) -> None:
    try:
        print(repr(fmt), repr(fmt.format(v)))
    except BaseException as e:
        print(repr(fmt), type(e).__name__, e)


def w(fmt: str) -> None:
    try:
        print(repr(fmt), repr(fmt.format(k=1)))
    except BaseException as e:
        print(repr(fmt), type(e).__name__, e)


for c in ['{', '}', 'a}', 'a{', '{0}{}', '{}{1}', '{!z}', '{!}', '{!r', '{0:{1:{2}}}', '{.}', '{[}', '{0[}',
          '{:{:{}}}', '{0.}', '{0!rr}', '{0!:}', '{ }', '{-1}', '{0:}}', '{ 0}', '{99999999999999999999}',
          '{:x{}}', '{ {}}', '{:{{}', '{0[a]b}', '{0[1]a}', '{0.real[0]}', '{0.nope}', '{0[5]}', '{0[-1]}',
          '{x}', '{:{ }}', '{!é}', '{!', '{0!', '{0!r:{}}', '{0[1]}', '{0[1]:>4}']:
    t(c, [1, 2], 2, 3)
u('{2}', 1)
u('{0}', 1)
u('{} {}', 1)
u('{:>{}}', 'a')
u('{:s}', None)
u('{0:%Y}', 1)
u('{:d}', 'x')
u('{:q}', 1.5)
u('{:,s}', 'x')
w('{k}{k}')
u('{0[x y]}', {'x y': 3})
u('{0[}]}', {'}': 3})
w('no fields')
w('{j}')
w('{k:{k}}')
