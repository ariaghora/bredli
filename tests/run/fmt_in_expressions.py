# `%` formatting inside larger expressions: concatenation, comparison, conditional, call arguments
def show(label: str, v: float) -> str:
    return "%s=%.2f" % (label, v)


n: int = 7
print("a" + "%d" % n + "b")
print(("%d" % n) * 2)
print(len("%5d" % n), len("%s" % "é"))
print(("%d" % n) == "7", "%d" % n < "8")
print(show("pi", 3.14159), show("e", 2.71828))
print(("%d%%" % n) if n > 5 else "low")
print("%s" % ("%d" % n))
percent_d: str = "%%d"
print((percent_d % ()) % n)
print("%s" % (n % 4), n % 4)
print("%d" % (n % 4) + "|" + "%d" % (-n % 4))
