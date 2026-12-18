import _string
import string

# Direct _string.formatter_parser tests
for s in [
    "",
    "hello",
    "a{{b}}c",
    "{0}",
    "{a.b[0]!r:>10}",
    "{x:{width}.{prec}f}",
    "{}",
    "{!s}",
    "{:d}",
    "pre{a[k].m!a:^5}post",
    "{{}}",
    "{{{0}}}",
    "{a[b[0]]}",
    "{a[b{0}]}",
    "{a:{b:{c}}}",
    "{a!r:{b}}",
    "{a!:}",
    "a{{",
    "a}}",
]:
    print("P:", repr(s), list(_string.formatter_parser(s)))

# Laziness check
it = _string.formatter_parser("a{0}{")
print("lazy1:", next(it))
try:
    next(it)
except ValueError as e:
    print("lazy2:", str(e))

# Error cases for formatter_parser
for bad in ["{", "}", "{a", "a}", "{a!}", "{a!rr}", "{a!r", "{a:b", "{a!r:b", "{a[0}", "{a{b}}"]:
    try:
        list(_string.formatter_parser(bad))
    except ValueError as e:
        print("PE:", repr(bad), str(e))

# Direct _string.formatter_field_name_split tests
for fn in ["", "0", "01", "-1", "a", "a.b", "a[0]", "a[01]", "a[-1]", "a.b[0].c[key]", "[0]", ".a", "0.x[1]", "0.1", "a.0", "a[x.y]"]:
    first, rest = _string.formatter_field_name_split(fn)
    print("S:", repr(fn), repr(first), list(rest))

# Error cases for formatter_field_name_split
for bad_fn in ["a.", "a[]", "a[0", "a[0]x", "a[0]..b", "a[0].", "a.b["]:
    try:
        first, rest = _string.formatter_field_name_split(bad_fn)
        list(rest)
    except ValueError as e:
        print("SE:", repr(bad_fn), str(e))

# Unmodified CPython Lib/string/__init__.py tests
print("ascii:", len(string.ascii_letters), len(string.digits), len(string.hexdigits))
print("capwords:", string.capwords("  hello   world\tfoo "))
fmt = string.Formatter()
print("fmt1:", fmt.format("{0} + {1} = {res:04d}", 2, 3, res=5))
print("fmt2:", fmt.format("{d[k]!r} {v[1]}", d={"k": "hi"}, v=[10, 20]))
print("fmt3:", fmt.vformat("{a:.{p}f}", (), {"a": 3.14159, "p": 2}))
tpl = string.Template("Hello $who, cost is $$${amt}!")
print("tpl:", tpl.substitute(who="Canopy", amt=42))
print("tpl_safe:", tpl.safe_substitute(who="World"))
