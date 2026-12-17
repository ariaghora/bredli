# str(), bool(), print sep/end and function boundaries keep non-ASCII text intact
def echo(s: str) -> str:
    return s


def count(s: str) -> int:
    return len(s)


def wrap(s: str, n: int) -> str:
    r: str = ''
    for i in range(n):
        r = '«' + r + '»'
    return r + s


print(str('é'), str('日本'), str('😀'))
print(len(str('é')), len(str('日本') + str('😀')), str('é') == 'é')
s: str = str('€') + str(12) + str(None) + str(True)
print(s, len(s))
print(echo('é'), count('日本語'), echo('😀') + echo('€'))
print(wrap('x', 3), len(wrap('x', 3)))
print(bool('é'), bool('😀'), bool(''), bool(' '))
print('a', 'é', '€', '😀', sep='é')
print('x', 'y', sep='€', end='😀\n')
sep: str = '→'
end: str = '←\n'
print(1, 2.5, True, None, 'é', sep=sep, end=end)
t: str = echo(echo(str(echo('日'))))
print(t, len(t), t == '日', t + t == '日日')
