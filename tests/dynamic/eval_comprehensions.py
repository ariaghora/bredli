# Differential test: list/set/dict comprehensions, lazy generator expressions,
# PEP 572 walrus scoping, and compiled-code interop inside eval/exec/compile.
import types

# 1. List, set, dict comprehensions (multi-for, multi-if, unpacking, nested)
print("lc:", eval("[x * x for x in range(6) if x % 2 == 0]"))
print("lc_multi:", eval("[(i, j) for i in range(3) for j in range(3) if i < j]"))
print("lc_unpack:", eval("[(a, b, rest) for a, *rest, b in [(1, 2, 3, 4), (5, 6)]]"))
print("sc:", eval("sorted({x % 3 for x in range(10)})"))
print("dc:", eval("{k: v * 10 for k, v in [('a', 1), ('b', 2), ('c', 3)] if v != 2}"))
print("matrix:", eval("[[i * 10 + j for j in range(3)] for i in range(2)]"))
print("eval_loc:", eval("[x + k for x in a]", {}, {"a": [1, 2, 3], "k": 100}))

# 2. Scope isolation, PEP 572 walrus target leaking to enclosing non-comp scope, closures
ns = {}
exec("""
x = 'outer'
r = [x * 2 for x in range(3)]
isolated = x

w_mod = [last_m := i * 3 for i in range(4)]

def with_walrus():
    vals = [last_f := n + 10 for n in range(4) if n % 2 == 1]
    return vals, last_f

def nested_walrus():
    res = [[z := i + j for j in range(2)] for i in range(3)]
    return res, z

fns = [lambda: i for i in range(3)]
late_bind = [f() for f in fns]
""", ns)
print("iso:", ns["r"], ns["isolated"])
print("walrus_mod:", ns["w_mod"], ns["last_m"])
print("walrus_fn:", ns["with_walrus"]())
print("nested_walrus:", ns["nested_walrus"]())
print("late_bind:", ns["late_bind"])

# 3. Lazy generator expressions (standalone, sole call argument, compiled consumers)
g = eval("(x * x for x in range(6) if x % 2 == 1)")
print("genexp_is_gen:", isinstance(g, types.GeneratorType))
print("genexp_step:", next(g), list(g))
print("genexp_sum:", eval("sum(x * 2 for x in range(5))"))
print("genexp_any_all:", eval("any(x > 3 for x in range(5))"), eval("all(x < 10 for x in range(5))"))
print("genexp_minmax:", eval("min(x * x for x in [-3, 1, 2])"), eval("max(x * x for x in [-3, 1, 2])"))
print("genexp_containers:", eval("tuple(x + 1 for x in range(3))"), eval("sorted(set(x % 2 for x in range(5)))"))
print("genexp_nested:", eval("list((i, j) for i in range(3) for j in range(i))"))
print("genexp_compiled_sum:", sum(eval("(x + 1 for x in range(4))")))

# Verify laziness and eager outer iterable check
log_lazy = []
g_lazy = eval("((log.append(x), x * 10)[1] for x in range(4))", {"log": log_lazy})
print("lazy_0:", list(log_lazy))
print("lazy_1:", next(g_lazy), list(log_lazy))
print("lazy_rest:", list(g_lazy), list(log_lazy))
try:
    eval("(x for x in 123)")
    print("UNEXPECTED_OK")
except TypeError:
    print("eager_iter_err: OK")

# 4. Compiled code objects with comprehensions and genexps
co_g = compile("sum(i * i for i in range(n))", "g.py", "eval")
print("co_genexp:", eval(co_g, {"n": 5}), eval(co_g, {"n": 6}))

# 5. PEP 572 / comprehension syntax errors
for label, bad in [
    ("walrus_iter", "[x for x in (y := [1, 2])]"),
    ("walrus_rebind", "[x := 1 for x in range(3)]"),
    ("walrus_class", "class C:\n    a = [y := x for x in range(2)]\n"),
    ("unparen_genexp", "f(x for x in a, 1)"),
]:
    try:
        compile(bad, "<c>", "exec")
        print("UNEXPECTED_OK:", label)
    except SyntaxError:
        print("SyntaxError OK:", label)
