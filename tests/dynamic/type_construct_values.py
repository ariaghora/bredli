# the builtin types called through a class value (the classes come out of a list, so the call goes through rt_val_call): argument counts,
# int(s, base), str(x, encoding), dict(x) and NoneType() like CPython (the metaclass `type` is in type_construct_meta: a program that can
# call `type` through a value cannot also call a value with three arguments)
def run(label, t, args):
    try:
        if len(args) == 0:
            r = t()
        elif len(args) == 1:
            r = t(args[0])
        elif len(args) == 2:
            r = t(args[0], args[1])
        elif len(args) == 3:
            r = t(args[0], args[1], args[2])
        elif len(args) == 4:
            r = t(args[0], args[1], args[2], args[3])
        else:
            r = t(args[0], args[1], args[2], args[3], args[4])
        if r is None or isinstance(r, (int, float, str, list, tuple, dict)):
            print(label, "->", repr(r))
        else:
            print(label, "->", type(r).__name__)
    except Exception as e:
        print(label, "->", type(e).__name__ + ": " + str(e))


def func():
    return 1


def func1(x):
    return x


class Box:
    def meth(self):
        return 1

    def __call__(self):
        return 2


box = Box()
ts = [int, float, bool, str, list, tuple, set, frozenset, dict]
for t in ts:
    run(t.__name__ + " no args", t, [])
    run(t.__name__ + " two args", t, [1, 2])
    run(t.__name__ + " four args", t, [1, 2, 3, 4])
    run(t.__name__ + " five args", t, [1, 2, 3, 4, 5])

for base in [2, 8, 10, 16, 36, 0]:
    for text in ["10", "0x1f", "0b101", "0o17", "z", "Zz", " 7 ", "-12", "+7", "1_0", "1__0", "_1", "1_", "0x_1f", "0x", "017", "00", "0_0", "0_1", "", "12", "9", "٣", "٣٤"]:
        run("int(%r, %d)" % (text, base), int, [text, base])

run("int bad base type", int, ["10", 2.0])
run("int str base", int, ["10", "2"])
run("int None base", int, ["10", None])
run("int bool base", int, ["10", True])
run("int base 1", int, ["10", 1])
run("int base 37", int, ["10", 37])
run("int base -1", int, ["10", -1])
run("int non-string", int, [5, 10])
run("int float non-string", int, [5.5, 10])
run("int None non-string", int, [None, 10])
run("int huge invalid", int, ["99999999999999999999x", 10])
run("float two args", float, ["1", 2])

run("dict mapping", dict, [{1: 2}])
run("dict pairs", dict, [[(1, 2), (3, 4)]])
run("dict empty list", dict, [[]])
run("dict bad pair length", dict, [[(1, 2, 3)]])
run("dict int", dict, [5])
run("dict None", dict, [None])
run("dict two", dict, [{}, {}])

run("str encoding", str, [1, "utf8"])
run("str str encoding", str, ["a", "utf8"])
run("str list encoding", str, [[], "utf8"])
run("str bad encoding", str, [1, 2])
run("str None encoding", str, [1, None])
run("str three", str, [1, "utf8", "strict"])
run("str bad errors", str, [1, "utf8", 3])
run("str four", str, [1, "utf8", "strict", 4])

NoneType = type(None)
run("NoneType()", NoneType, [])
run("NoneType(1)", NoneType, [1])

