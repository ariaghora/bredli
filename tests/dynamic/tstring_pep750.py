# PEP 750 t-strings and string.templatelib differential test.
from string.templatelib import Template, Interpolation, convert

x = 42
name = "world"
w = 5

cases = [
    t"",
    t"hello",
    t"hello {name}!",
    t"{x!r:>6}",
    t"{x=}",
    t"{x = !s:>5}",
    t"{x = :03d}",
    t"{x = }",
    t"{{literal}} {x}",
    t"a{1}" t"b{2}",
    t"a" t"b",
    rt"raw\n{x}",
    tr"raw\n{x}",
    T"upper{x}",
    t"""multi
{x + 1}""",
    t"{x:{w}}",
    t"{1, 2}",
    t"outer {t'inner {x}'}",
    t"val={f'{x:03d}'}",
    t"\N{DAGGER}{x}",
]
for i, tmpl in enumerate(cases):
    print(f"c{i}:", repr(tmpl), str(tmpl) == repr(tmpl), tmpl.strings, tmpl.values, list(tmpl))
    for ip in tmpl.interpolations:
        print("  ip:", repr(ip.value), repr(ip.expression), repr(ip.conversion), repr(ip.format_spec))

ta = t"a{1}"
tb = t"b{2}"
tc = ta + tb
print("add:", repr(tc), tc.strings, tc.values, list(tc))
print("add_plain:", repr(t"a" + t"b"), (t"a" + t"b").strings)
print("add_ips:", repr(t"{1}" + t"{2}"), (t"{1}" + t"{2}").strings)
print("eq:", ta == ta, ta == t"a{1}", t"" == t"")
print("bool:", bool(t""), bool(t"a"))
print("mod:", Template.__module__, Interpolation.__module__)
print("ma:", Interpolation.__match_args__)
print("ctor_empty:", repr(Template()), Template().strings, Template().interpolations)
print("ctor_mix:", repr(Template("a", "b", Interpolation(1, "x"), "c")))
print("ctor_ip:", repr(Template(Interpolation(1, "x"))))
print("ip_def:", repr(Interpolation(1)))
print("ip_kw:", repr(Interpolation(1, expression="e", conversion="r", format_spec=".2f")))
print("conv:", repr(convert("hi", None)), repr(convert("hi", "s")), repr(convert("hi", "r")), repr(convert("hi", "a")))

match t"{x!r:>5}".interpolations[0]:
    case Interpolation(v, e, c, s):
        print("match:", v, e, c, s)

for label, fn in [
    ("bad_conv", lambda: Interpolation(1, conversion="z")),
    ("bad_expr", lambda: Interpolation(1, 2)),
    ("bad_spec", lambda: Interpolation(1, "x", "r", 3)),
    ("bad_tpl", lambda: Template(123)),
    ("add_str", lambda: ta + "b"),
    ("add_int", lambda: ta + 1),
    ("conv_err", lambda: convert("x", "z")),
]:
    try:
        fn()
        print("err", label, "NO_ERR")
    except Exception as exc:
        print("err", label, type(exc).__name__)

try:
    ta.strings = ()
    print("ro_strings NO_ERR")
except AttributeError:
    print("ro_strings AttributeError")

try:
    ta.interpolations[0].value = 99
    print("ro_value NO_ERR")
except AttributeError:
    print("ro_value AttributeError")
