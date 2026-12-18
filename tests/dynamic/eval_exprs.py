# Step 2a differential test: eval() expressions, literals, containers, operators, lambdas
print("arith:", eval("1 + 2 * 3 - 4 // 2 + 5 % 3"))
print("pow:", eval("-2 ** 2"), eval("2 ** -3"), eval("2 ** 3 ** 2"))
print("bigint:", eval("10 ** 40 + 0x1_0000_0000_0000_0000_0000 + 0b1010_0101 + 0o777"))
print("float:", eval(".5 + 1.5e-2 + 1_0.2_5"))
print("str:", eval('"a\\nb" + "c" "d" + r"\\n" + "\\x41\\u03b1"'))
print("bytes:", eval("b'hi\\x00\\x41' + rb'\\n'"))
print("const:", eval("True"), eval("False"), eval("None"), eval("..."))
print("cont:", eval("[1, *[2, 3], 4]"), eval("(1, *(2, 3))"), eval("sorted({1, *{2, 3}})"), eval("{'a': 1, **{'b': 2, 'a': 9}}"))
print("bit:", eval("(0b1100 & 0b1010) | (0b0101 ^ 0b0011)"), eval("~5"), eval("1 << 10"), eval("1024 >> 3"))
print("bool:", eval("0 or '' or 'hit' or 1/0"), eval("1 and 2 and 0 and 1/0"))
print("cmp:", eval("1 < 2 <= 2 < 3"), eval("1 < 3 < 2"), eval("2 in [1, 2, 3]"), eval("4 not in (1, 2)"), eval("None is None"), eval("None is not 0"))
print("ternary:", eval("'yes' if 3 > 2 else 'no'"), eval("'yes' if 0 else 'no'"))
print("walrus:", eval("(w := 7) * w"))
print("slice:", eval("[0, 1, 2, 3, 4, 5][1:5:2]"), eval("'abcdef'[::-1]"))
print("lambda:", eval("(lambda x, y=10, *a, z=1, **kw: (x, y, a, z, sorted(kw.items())))(1, 2, 3, 4, z=5, k=6)"))
print("nested_eval:", eval("eval('6 * 7') + 1"))
print("builtins:", eval("sum([1, 2, 3])"), eval("sorted([3, 1, 2], reverse=True)"), eval("list(map(lambda x: x * 2, filter(lambda x: x > 1, [1, 2, 3])))"))
print("f3:", eval("divmod(17, 5)"), eval("pow(2, 10, 100)"), eval("round(3.14159, 2)"), eval("hex(255)"), eval("bin(10)"), eval("oct(10)"))

# Chained comparison evaluates middle expression once
hits = []
def bump(v):
    hits.append(v)
    return v
print("chain_once:", eval("1 < bump(2) < 3", {"bump": bump}), hits)
