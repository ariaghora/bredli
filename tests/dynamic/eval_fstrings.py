# Differential test: PEP 498 / PEP 701 f-strings inside eval, exec, and compile.

x = 42
s = "h\u00e9llo"
w = 8
p = 3
val = 3.1415926
d = {"k": "V", "n": 7}

# Basic interpolation, expressions, and PEP 701 nested quotes / nested f-strings
print("basic:", eval('f"x={x}, s={s}, sum={x + 8}"'))
print("nested_quotes:", eval('f"hello {"world"} and {d["k"]} and {d[\'n\']}"'))
print("nested_fstr:", eval('f"outer {f"mid {f"in {x * 2}"}"}"'))

# Conversions (!s, !r, !a)
print("conv:", eval('f"{s!s} | {s!r} | {s!a}"'))
print("conv_spec:", eval('f"{s!r:>12} | {s!a:<14}"'))

# Debug '=' specifiers (with/without spaces, conversions, format specs, comparisons)
print("debug1:", eval('f"{x=}"'), "|", eval('f"{x = }"'))
print("debug2:", eval('f"{s=}"'), "|", eval('f"{s = !s}"'), "|", eval('f"{s = !a}"'))
print("debug3:", eval('f"{x=:>5}"'), "|", eval('f"{val = :{w}.{p}f}"'))
print("debug_eq:", eval('f"{x == 42 = }"'), "|", eval('f"{x != 0 = }"'))

# Dynamic format specs
print("dyn_spec:", eval('f"{val:{w}.{p}f}"'), "|", eval('f"{x:0{w}x}"'))

# Raw f-strings (rf / fr / RF / Fr)
print("raw:", eval(r'rf"a\nb{x}\t"'), "|", eval(r'fr"c\nd{x}"'), "|", eval(r'RF"{x}\n"'))

# Multiline triple-quoted f-strings + multiline expressions inside {}
print("multiline:", eval('f"""line1 {x}\nline2 {1 +\n    2}"""'))

# Adjacent string and f-string concatenation
print("concat:", eval('"A" f"-{x}-" "B" f"-{s!r}"'))

# Escaped braces, walrus, tuple expressions
print("braces:", eval('f"{{x}} {x} }} {{"'))
print("walrus:", eval('f"{(z := x + 1)}"'), eval("z"))
print("tuple:", eval('f"{1, 2}"'))

# Custom __format__ on dynamically created class
ns = {}
exec("""
class Box:
    def __init__(self, v):
        self.v = v
    def __format__(self, spec):
        return f"Box({self.v}:{spec})"

fmt_out = f"{Box(7)} | {Box(7):hi} | {Box(7)!r:}"
""", ns)
print("custom_fmt:", ns["fmt_out"].split(" | ")[0], ns["fmt_out"].split(" | ")[1])

# Compiled reusable f-string code object
co = compile('f"{name}: {score:.1f}"', "fmt.py", "eval")
print("code_reuse:", eval(co, {"name": "A", "score": 9.25}), eval(co, {"name": "B", "score": 10}))

# Syntax errors in f-strings
for bad in ['f"{}"', 'f"a}b"', 'f"{1!x}"', 'f"{1 + 2"', 'b"a" f"{x}"']:
    try:
        compile(bad, "<f>", "eval")
        print("UNEXPECTED_OK:", bad)
    except SyntaxError:
        print("SyntaxError OK:", bad)
