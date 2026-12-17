# s += x and s = s + x on str: aliases, list entries, dict keys, function arguments and unicode behave like CPython after in-place appends


def build(piece: str, count: int) -> str:
    s = ""
    for _ in range(count):
        s += piece
    return s


def add(s: str, x: str) -> str:
    s += x
    return s


def add_chain(s: str, x: str) -> str:
    s = s + x + "|" + x
    return s


def alias_then_append() -> None:
    s = build("abc", 200)
    t = s
    s += "x"
    print(len(s), len(t), s[-3:], t[-3:], t == s, s == t + "x")
    t += "y"
    print(len(s), len(t), s[-3:], t[-3:], s == t)
    u = s
    s += "1"
    u += "2"
    s += "3"
    u += "4"
    print(s[-4:], u[-4:], len(s), len(u), s[:-2] == u[:-2])
    for i in range(300):
        s += str(i)
        if i % 3 == 0:
            u = s
        if i % 5 == 0:
            u += "?"
    print(len(s), len(u), s[-12:], u[-12:], s[:100] == u[:100])


def prefix_alias() -> None:
    s = ""
    snaps: list[str] = []
    for i in range(400):
        s += chr(97 + i % 26)
        if i % 37 == 0:
            snaps.append(s)
    print(len(snaps), [len(x) for x in snaps], snaps[-1] == s[: len(snaps[-1])])
    snaps[3] += "!"
    snaps[3] += "?"
    print(snaps[3][-5:], len(snaps[3]), len(snaps[4]), snaps[4][-3:], s[len(snaps[3]) - 2 : len(snaps[3]) + 2])
    s += "END"
    print(s[-6:], len(s), snaps[-1][-3:])


def every_step_kept() -> None:
    s = ""
    keep: list[str] = []
    for i in range(1500):
        s += str(i % 10) + "é"[0 : i % 2]
        keep.append(s)
    ok = True
    total = 0
    for i in range(len(keep) - 1):
        a = keep[i]
        b = keep[i + 1]
        if len(b) < len(a) or b[: len(a)] != a:
            ok = False
        total += len(a)
    print(ok, total, len(keep[-1]), keep[10], keep[100][-8:])


def dict_keys() -> None:
    s = build("k", 130)
    d: dict[str, int] = {}
    keys: list[str] = []
    for i in range(300):
        s += chr(48 + i % 10)
        d[s] = i
        keys.append(s)
    fresh = build("k", 130)
    ok = 0
    for i in range(300):
        fresh += chr(48 + i % 10)
        if fresh in d and d[fresh] == i:
            ok += 1
    print(len(d), ok, d[keys[0]], d[keys[-1]], keys[7] in d, keys[7] + "z" in d)
    for k in keys:
        s2 = k
        s2 += "!"
        if s2 in d:
            ok += 1000
    print(ok, len(d))


def functions() -> None:
    base = build("ab", 150)
    r1 = add(base, "1")
    r2 = add(base, "2")
    r3 = add(r1, "3")
    r4 = add(r1, "4")
    r5 = add_chain(base, "z")
    r6 = add_chain(r2, "y")
    print(len(base), base[-2:], r1[-3:], r2[-3:], r3[-4:], r4[-4:], r5[-6:], r6[-8:])
    out = base
    for i in range(50):
        out = add(out, str(i))
        if i % 10 == 0:
            r1 = add(out, "|")
    print(len(out), out[-10:], len(r1), r1[-6:], base == out[: len(base)])


def unicode_appends() -> None:
    s = ""
    for _ in range(120):
        s += "aé€😀"
    t = s
    s += "ü"
    print(len(s), len(t), s[0], s[1], s[2], s[3], s[-1], s[-2], s[200], s[479], t[-1])
    print(s[1:6], s[-5:], s[::97], ord(s[3]), ord(s[-1]), ord(t[-1]))
    n = 0
    for ch in s:
        if ch == "é":
            n += 1
    s += "€" + "😀"
    t += "z"
    print(n, len(s), len(t), s[-3:], t[-3:], s[480], s[481], s[482], s[-1])
    parts: list[str] = []
    w = ""
    for i in range(100):
        w += "€" if i % 2 == 0 else "😀"
        w += "x"
        parts.append(w)
    print(len(w), len(parts[0]), len(parts[50]), parts[50][-3:], parts[1][0], parts[1][1], parts[1][2], parts[1][3])


def empties() -> None:
    e = ""
    e += ""
    e += "a"
    f = ""
    f += e
    f += f
    e += "b"
    print(repr(e), repr(f))
    big = build("xyz", 120)
    g = ""
    g += big
    h = g
    g += "1"
    h += "2"
    big += "3"
    print(g[-3:], h[-3:], big[-3:], len(g), len(h), len(big))
    z = ""
    for _ in range(10):
        z += ""
        z = z + ""
    print(repr(z), len(z))


def doubling() -> None:
    s = "ab"
    for i in range(12):
        s += s
        if i % 4 == 0:
            s += str(i)
    print(len(s), s[:6], s[-6:])
    t = build("q", 300)
    t = t + t
    t = t + t + t
    u = t
    t += t
    print(len(t), len(u), t[-3:], u == t[: len(u)])
    v = build("r", 100)
    for _ in range(5):
        v = v + str(len(v)) + v
    print(len(v), v[:5], v[-5:])


def percent_assign() -> None:
    s = ""
    for _ in range(150):
        s += "%%x"
    s %= ()
    print(len(s), s[:6], s[-4:])


alias_then_append()
prefix_alias()
every_step_kept()
dict_keys()
functions()
unicode_appends()
empties()
doubling()
percent_assign()

g1 = build("m", 100)
g2 = g1
for i in range(200):
    g1 += "n"
    g2 = g2 + "o"
    if i % 50 == 0:
        g3 = g1
        g1 = g1 + g2[-2:] + g3[-1:]
print(len(g1), len(g2), g1[-6:], g2[-6:], g1 == g2)
