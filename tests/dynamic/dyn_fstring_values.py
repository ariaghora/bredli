# f-strings and format() on tagged Values: every tag, untyped (specialised) functions, mixed lists, dict values, retyped variables
class Q:
    def __init__(self, n: int) -> None:
        self.n = n


def show(a):
    return f"<{a}|{a!r}|{a!s}|{a!a}>"


def pad(a, w):
    return f"[{a:>{w}}]"


def num(a, spec):
    return f"[{a:{spec}}]"


def dbg(a):
    return f"{a=} {a = !s} {a=!r:>8} {a=:}"


def dbg_spec(a):
    return f"{a=:>8}"


mixed = [1, -2.5, "str", True, 255, 1e22, "é€", None, [1, "b"], (3, 4.5), {"k": 1}]
for v in mixed:
    print(show(v))
    print(dbg(v))
for v in mixed[:7]:
    print(pad(v, 12))
    print(dbg_spec(v))

for v in [42, -42, 3.14159, 0.0, 1234567, True, False, -2.5e-5]:
    print(num(v, ""), num(v, "8"), num(v, "<8"), num(v, "^8"), num(v, "+"), num(v, " "))
    print(num(v, "012,"), num(v, "_"), num(v, ".3f"), num(v, "e"), num(v, ".2E"), num(v, "g"), num(v, "G"), num(v, "%"), num(v, "010.1f"), num(v, "n"))

for v in [42, -42, 1234567, True, False, 65]:
    print(num(v, "b"), num(v, "x"), num(v, "#X"), num(v, "#o"), num(v, "012,d"), num(v, "_d"), num(v, "=+8d"), num(v, "08b"))

for v in [65, 233, 8364, 128512, True]:
    print(num(v, "c"), num(v, "^5c"), num(v, "*>4c"))

for s in ["", "a", "hello world", "é€😀"]:
    print(num(s, ""), num(s, "10"), num(s, ">10"), num(s, "^10"), num(s, "*<10"), num(s, ".3"), num(s, "10.3s"), num(s, "010"))

d = {"a": 1, "b": 2.5, "c": "three"}
for k in d:
    print(f"{k}: {d[k]!r:>8} {d[k]:<8}|")

x = 5
print(f"{x:03d} {x:+} {x!r:>4}")
x = 2.5
print(f"{x:6.2f} {x!r} {x=}")
x = "now a string"
print(f"{x:.8} {x!r:>16} {x=}")
x = [1, 2]
print(f"{x} {x!r} {x=} {x!s:>10}")

w, p = 12, 3
for v in [3.14159265, 2.0, "text", -1234.5]:
    print(f"[{v:{w}.{p}}] [{v:<{w}.{p}}] [{v:{w}.{p}f}]" if v != "text" else f"[{v:{w}.{p}}] [{v:<{w}.{p}}]")

q = Q(7)
print(f"{q.n:>4} {q.n!r:*^7}")
print(format(mixed[0], "05d"), format(mixed[1], ".2f"), format(mixed[2], "^9"), format(mixed[3]), format(mixed[7]), format(mixed[8]))
