# idioms of CPython Lib files with Values: builtins and set.add as values, int()/float() of a Value, map, hasattr of a dunder
def conv(x):
    return int(x), float(x)


def has(x, name):
    return hasattr(x, name)


def power(b, e):
    return b**e, pow(b, e)


print(conv(3), conv(2.5), conv(True))
selected = set()
add = selected.add
add(1)
add(2)
print(sorted(selected))
print(list(map(str, [1, 2, 3])), list(map(lambda a, b: a + b, [1, 2], [10, 20])))
print(has([1], "__getitem__"), has(3, "__getitem__"), has(3, "__index__"))
print(int.from_bytes(b"\x01\x02"), int.from_bytes(b"\x01\x02", "little"))
print(power(2, 10), power(3, 2))
