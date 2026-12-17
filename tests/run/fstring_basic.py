# f-strings on typed values: fields, escapes, nesting, multi-line fields, conversions (quote reuse inside a field is tested by tests/fuzz_format.py)
x: int = 5
f1: float = 2.5
name: str = "world"
ok: bool = True
print(f"x = {x}")
print(f"hello {name}! {x} {f1} {ok}")
print(f"{x + 1} {x * f1} {name * 2} {name.upper()} {x > 3} {-x} {abs(-x)}")
print(f"{{literal}} {{{x}}} {{}} }}{{")
print(f"a" f"b{x}" "c" f'{name}', "d" f"{x}" "e")
print(f"{'single'} {f'nested {x}'}")
print(f"""{"triple"} {f'{x}'} {f"{x}"}""")
print(f'{name!r} {name!s} {name!a} {x!r} {f1!r} {ok!r} {x!s}')
s2: str = f"""line1 {x}
line2 {
    x
    + 1
} end {"no" if x == 5 else 'yes'}"""
print(s2)
print(rf"\n{x}\t", fr"{name}\d", Rf"\{x}", rf"\\{x}")
print(f"tab\t{x}\\{x}\x41é\101 \{x}")
print(f"{x:>4}|{x:<4}|{x:^4}|{x:04}|{x:+}|{name:>8}|{name:.2}|{f1:8.3f}|{ok:>6}")
print(f"{1, 2} {x if x > 3 else 0} {[x, 2]} {(x,)} {{'a': 1}}")
print(f"{x == 5} {x != 5} {x <= 5} {x >= 6}")
print(f"{ x } {  name  !r  } {x  : >3}")
print(f"{'a' 'b'} {'#'} {'{'} {'}'} {':'} {'!'}")
print(f"{x:{x}}|{name:{'>'}{10}}|{f1:{x}.{x - 3}f}")
print(f"", f"{''}", len(f"{x}{x}"), f"{x}" == "5")
print(f"{x}" + f"{x}", f"{x}" * 2, "-".join([f"{x}", f"{f1}"]))


def label(n: int, tag: str) -> str:
    return f"{tag}={n:03d}"


print(label(7, "a"), label(123456, "b"))
total: int = 0
for i in range(3):
    total += i
    print(f"i={i} total={total} sq={i * i:>3}")
words: list[str] = [f"w{k}" for k in range(3)]
print(words, f"{words}", f"{len(words)}")
print(f"{x:#x} {x:#b} {x:#o} {255:X} {x:c}")
