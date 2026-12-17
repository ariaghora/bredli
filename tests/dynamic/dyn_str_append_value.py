# s += x on tagged Values: strings in lists, dicts, fields and unannotated parameters keep aliases, keys and snapshots exact


class Log:
    def __init__(self):
        self.text = ""
        self.count = 0

    def add(self, piece):
        self.text += piece
        self.count += 1
        return self


def app(x, y):
    x += y
    return x


def app3(x, y):
    x = x + y + y
    return x


vals = [1, "seed", 2.5, [1], "tail"]
v = vals[1]
for i in range(400):
    v += "ab"
w = v
v += "1"
w += "2"
print(len(v), len(w), v[-4:], w[-4:], v[:-1] == w[:-1], vals[1])
snaps = []
for i in range(600):
    v += str(i % 10)
    if i % 25 == 0:
        snaps.append(v)
ok = True
for i in range(len(snaps) - 1):
    if snaps[i + 1][: len(snaps[i])] != snaps[i]:
        ok = False
print(ok, len(snaps), [len(x) for x in snaps][:5], snaps[-1][-3:], len(v))

x = 1
x = "a"
for i in range(300):
    x += "b"
y = x
x = x + "c" + "d"
y += "!"
print(len(x), len(y), x[-4:], y[-4:])

base = "q" * 300
r1 = app(base, "1")
r2 = app(base, "2")
r3 = app3(r1, "3")
r4 = app3(r1, "4")
print(len(base), base[-2:], r1[-2:], r2[-2:], r3[-3:], r4[-3:])
print(app(1, 2), app(1.5, 2), app(True, 1), app((1,), (2,)))
lst = [1]
alias = lst
print(app(lst, [3]), alias, lst == alias, len(lst))
print(app3([1], [2]), app3((1,), (2,)), app3(3, 4), app3("a", "b"))

log = Log()
for i in range(500):
    log.add(chr(97 + i % 26))
snap = log.text
other = Log()
other.text = snap
for i in range(100):
    log.add("-")
    other.add("+")
print(len(log.text), len(other.text), log.count, other.count, log.text[-5:], other.text[-5:], len(snap), snap[-3:])

d = {"s": "x" * 300, "n": 1}
e = d["s"]
d["s"] += "!"
f = d["s"]
d["s"] += "?"
d["n"] += 1
print(len(e), len(f), len(d["s"]), e[-1], f[-1], d["s"][-2:], d["n"])
keys = {}
k = d["s"]
for i in range(200):
    k += chr(48 + i % 10)
    keys[k] = i
probe = d["s"]
hits = 0
for i in range(200):
    probe += chr(48 + i % 10)
    if probe in keys and keys[probe] == i:
        hits += 1
print(len(keys), hits, keys[probe], probe == k)

u = vals[1]
for i in range(150):
    u += "é€😀"
t = u
u += "z"
print(len(u), len(t), u[4], u[5], u[6], u[-1], t[-1], u[-2], u[100], ord(t[-1]))

z = vals[1]
z += ""
z = z + ""
e1 = vals[4]
e1 += e1
e1 += e1
for i in range(10):
    e1 += e1
print(repr(z), len(e1), e1[:8], e1[-8:])
