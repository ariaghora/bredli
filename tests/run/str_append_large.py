# 300000 appends to one string, four ways: the binary must stay linear in memory and time (it runs under the caps below)
# max-mem-mb: 256
# max-seconds: 5


def pieces(n: int) -> str:
    s = ""
    for i in range(n):
        s += str(i % 97)
        if i % 7 == 0:
            s += "ab"
    return s


def plus_form(n: int) -> str:
    s = ""
    for i in range(n):
        s = s + str(i % 89) + ","
    return s


def grow_until(n: int) -> str:
    s = ""
    while len(s) < n:  # len() of the growing string must not rescan it on every iteration
        s += "é€x"
    return s


class Box:
    def __init__(self) -> None:
        self.text = ""

    def add(self, x: str) -> None:
        self.text += x


a = pieces(300000)
print(len(a), a[1000:1040], a[-20:])
b = plus_form(300000)
print(len(b), b[1000:1040], b[-20:])
box = Box()
for i in range(300000):
    box.add(chr(97 + i % 26))
print(len(box.text), box.text[-20:])
words: list[str] = []
for i in range(300000):
    words.append("x")
print(len(words))
grown = grow_until(300000)
print(len(grown), grown[:3], grown[-3:])
