# Differential test for the native `array` core against CPython 3.15.3.
import array
from array import array as _array, ArrayType, typecodes

assert _array == array.array
assert ArrayType == array.array
print("typecodes:", typecodes)

# Itemsize check for all standard typecodes
for tc in ('b', 'B', 'u', 'w', 'h', 'H', 'i', 'I', 'l', 'L', 'q', 'Q', 'e', 'f', 'd', 'Zf', 'Zd'):
    a = array.array(tc)
    print(tc, a.typecode, a.itemsize, len(a), bool(a), repr(a))

# Basic integer arrays and bounds/overflow
ab = array.array('b', [-128, 0, 127])
print("b:", ab, ab.tolist(), list(ab))
aB = array.array('B', b'hello')
print("B:", aB, aB.tobytes())
ah = array.array('h', [-32768, 0, 32767])
aH = array.array('H', [0, 65535])
ai = array.array('i', [-10, 0, 42, 100])
aI = array.array('I', [0, 4294967295])
al = array.array('l', [-1, 0, 1])
aL = array.array('L', [0, 1, 2])
aq = array.array('q', [-(1 << 62), 0, (1 << 62)])
aQ = array.array('Q', [0, (1 << 63) + 12345, (1 << 64) - 1])
print("q/Q:", aq.tolist(), aQ.tolist())

# Float / half / complex arrays
ae = array.array('e', [0.0, 1.5, -2.25])
af = array.array('f', [0.5, -1.25, 3.0])
ad = array.array('d', [1.5, -2.5, 3.25])
print("floats:", ae.tolist(), af.tolist(), ad.tolist())
azf = array.array('Zf', [1+2j, -3.5+0j])
azd = array.array('Zd', [1.25-2.5j, 0+4j])
print("complex:", azf.tolist(), azd.tolist())

# Unicode arrays ('u' and 'w')
aw = array.array('w', 'hi\u00e9')
print("w:", repr(aw), aw.tolist(), aw.tounicode(), len(aw))
aw.fromunicode('!')
print("w2:", aw.tounicode(), aw[2])

# Bounds and type errors
for label, fn in [
    ("bad tc", lambda: array.array('z')),
    ("b hi", lambda: array.array('b', [128])),
    ("b lo", lambda: array.array('b', [-129])),
    ("B lo", lambda: array.array('B', [-1])),
    ("B hi", lambda: array.array('B', [256])),
    ("Q lo", lambda: array.array('Q', [-1])),
    ("Q hi", lambda: array.array('Q', [1 << 64])),
    ("i float", lambda: array.array('i', [1.5])),
    ("i str", lambda: array.array('i', 'abc')),
    ("w int", lambda: array.array('w', [1])),
    ("w multi", lambda: array.array('w', ['ab'])),
    ("frombytes bad len", lambda: array.array('i').frombytes(b'123')),
    ("empty pop", lambda: array.array('i').pop()),
    ("pop oob", lambda: array.array('i', [1]).pop(5)),
    ("remove miss", lambda: array.array('i', [1, 2]).remove(9)),
    ("index miss", lambda: array.array('i', [1, 2]).index(9)),
    ("oob get", lambda: array.array('i', [1])[2]),
    ("add diff", lambda: array.array('i', [1]) + array.array('d', [1.0])),
    ("add list", lambda: array.array('i', [1]) + [2]),
]:
    try:
        fn()
        print(label, "NO_ERR")
    except Exception as e:
        print(label, type(e).__name__)

# Indexing, slicing, slice assignment, deletion
x = array.array('i', [10, 20, 30, 40, 50])
print("idx:", x[0], x[-1], x[1:4], x[::-1], x[::2])
x[1] = 25
x[-1] = 55
print("set:", x)
x[1:3] = array.array('i', [21, 22, 23, 24])
print("slice grow:", x)
x[1:5] = array.array('i', [200])
print("slice shrink:", x)
x[::2] = array.array('i', [1, 2])
print("ext slice set:", x)
x[:] = x
print("self slice:", x)
del x[1]
print("del idx:", x)
y = array.array('i', [0, 1, 2, 3, 4, 5])
del y[1:5:2]
print("del ext slice:", y)

# Mutations: append, extend, insert, pop, remove, index, count, reverse, clear
m = array.array('i', [1, 2, 3])
m.append(4)
m.extend([5, 2, 6])
m.extend(array.array('i', [7]))
m.extend(m)
print("extended:", m)
m.insert(0, 99)
m.insert(-1, 88)
m.insert(1000, 77)
print("inserted:", m)
print("pop:", m.pop(), m.pop(0), m.pop(-2))
m.remove(2)
print("after remove:", m, "count(2):", m.count(2), "index(5):", m.index(5), "index(2, 2):", m.index(2, 2))
m.reverse()
print("reversed:", m)
m.clear()
print("cleared:", m, len(m))

# fromlist atomicity
fl = array.array('B', [1, 2])
try:
    fl.fromlist([3, 4, 999])
except OverflowError:
    print("fromlist atomic:", fl.tolist())
fl.fromlist([3, 4])
print("fromlist ok:", fl.tolist())

# byteswap + tobytes/frombytes
bs = array.array('H', [0x0102, 0x0304])
bs.byteswap()
print("byteswap H:", [hex(v) for v in bs])
bs.byteswap()
print("byteswap back:", [hex(v) for v in bs])
raw = bs.tobytes()
bs2 = array.array('H')
bs2.frombytes(raw)
print("roundtrip:", bs == bs2, bs2.tolist())

# +, +=, *, *=, comparisons, contains, buffer_info
c1 = array.array('i', [1, 2])
c2 = array.array('i', [3, 4])
print("add:", c1 + c2)
c1 += c2
print("iadd:", c1)
print("mul:", array.array('i', [1, 2]) * 3, 2 * array.array('i', [5, 6]))
c3 = array.array('i', [7, 8])
c3 *= 3
print("imul:", c3)
print("cmp:", array.array('i', [1, 2]) == array.array('d', [1.0, 2.0]),
      array.array('i', [1, 2]) == [1, 2],
      array.array('i', [1, 2]) < array.array('d', [1.0, 3.0]),
      array.array('i', [1, 2]) <= array.array('i', [1, 2]),
      array.array('i', [2]) > array.array('i', [1, 9]),
      2 in array.array('i', [1, 2, 3]),
      9 in array.array('i', [1, 2, 3]))
addr, length = c3.buffer_info()
print("buffer_info:", isinstance(addr, int), addr > 0, length)
