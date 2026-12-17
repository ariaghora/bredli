# str.format and format specs with user-class arguments.
class P:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return "P(" + str(self.x) + "," + str(self.y) + ")"


class Q:
    def __init__(self) -> None:
        self.name = "qq"
        self.items = [10, 20, 30]


print("{} {}".format(1, "two"))
print("{0} {1} {0}".format("a", "b"))
print("{x} {y}".format(x=1, y=2.5))
print("{0}-{k}".format(7, k="v"))
print("{{}} {{{}}}".format(5))
print("{:>8}|{:<8}|{:^8}|".format("ab", "cd", "ef"))
print("{:*^9}".format("mid"))
print("{:08.3f}".format(3.14159))
print("{:,}".format(1234567))
print("{:x} {:X} {:o} {:b} {:#x}".format(255, 255, 8, 5, 255))
print("{:e}".format(12345.678))
print("{:.2%}".format(0.256))
print("{!r} {!s} {!a}".format("q'q", "q'q", "é"))
print("{!r:>8}".format("ab"))
print("{:{}}".format(3, 5))
print("{:{}.{}f}".format(3.14159, 10, 2))
print("{:{w}}|{:{w}.{p}}".format(1, 2.0, w=6, p=3))
print("{0:{1}}{1}".format(1, 3))
print("{0[1]}".format([5, 6]))
print("{0[k]}".format({"k": 1}))
print("{a[k]} {a[j]}".format(a={"k": 1, "j": "s"}))
print("{0.real} {0.imag}".format(2.5))
print("{0.x} {0.y}".format(P(1, 2)))
q = Q()
print("{0.name} {0.items[1]}".format(q))
print("{}".format(P(1, 2)))
print("{!s}".format(P(1, 2)))
print("{}".format(None), "{}".format(True), "{:d}".format(True))
print("{}".format([1, "a", (2, 3)]), "{}".format({"a": 1}))
print("{[0]}".format([7]))
print("".format())
print("{}{}{}".format("a", "b", "c") + "!")
print("{:>{}}".format("a", 4))
print("{:{}{}}".format(1, "<", 4) + "|")
print("a{{b}}c{}".format(5))
print("é{}é".format("ü"))
print("{:10}|{:<10}|".format(12, 3.5))
print("{:_}".format(1000000))
print("{0!r:^{1}}".format("s", 7))
t = "{} is {}"
print(t.format("x", 3))
n = 4
print("{} {}".format(n, n * 2.5))
print("%s" % "{}".format(1))
s = "{:>5}"
print(s.format(1) + s.format("ab"))
print("{a}{b}".format(b=1, a=2))
