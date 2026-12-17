# truthiness of 0, 0.0, -0.0, '', ' ', negatives via bool() and if
print(bool(0), bool(1), bool(-1), bool(0.0), bool(-0.0), bool(0.5), bool(-0.5))
print(bool(''), bool(' '), bool('0'), bool('False'), bool('a'), bool(None))
print(bool(True), bool(False), bool(9223372036854775807))
print(bool(-9223372036854775807 - 1), bool(1e-300), bool(5e-324))


def show_int(n: int) -> None:
    if n:
        print('int true', n)
    else:
        print('int false', n)


def show_float(x: float) -> None:
    if x:
        print('float true', x)
    else:
        print('float false', x)


def show_str(s: str) -> None:
    if s:
        print('str true', s)
    else:
        print('str false', s)


for i in range(-1, 2):
    show_int(i)
show_float(0.0)
show_float(-0.0)
show_float(0.1)
show_float(-3.5)
show_str('')
show_str(' ')
show_str('0')
show_str('abc')
show_int(True)
show_int(False)
