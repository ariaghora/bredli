import _contextvars
import contextvars
import warnings

v1 = contextvars.ContextVar("v1")
v2 = contextvars.ContextVar("v2", default=10)
print("names:", v1.name, v2.name)
print("default:", v2.get(), v1.get("fallback"))

try:
    _ = v1.get()
except LookupError:
    print("missing: LookupError")

t1 = v1.set(42)
print("set:", v1.get(), t1.var == v1, t1.old_value == contextvars.Token.MISSING)
t2 = v1.set(99)
print("set2:", v1.get(), t2.old_value)
v1.reset(t2)
print("reset2:", v1.get())
v1.reset(t1)
print("reset1:", v1.get("gone"))

try:
    v1.reset(t1)
except RuntimeError:
    print("double-reset: RuntimeError")

t_other = v2.set(77)
try:
    v1.reset(t_other)
except ValueError:
    print("wrong-var: ValueError")
    v2.reset(t_other)

try:
    _ = _contextvars.Token()
except RuntimeError:
    print("direct-token: RuntimeError")

v1.set("outer")
snap = contextvars.copy_context()
print("snap:", len(snap), v1 in snap, snap[v1], snap.get(v2, -1))


def inside(a: int, b: int = 1) -> tuple[object, int]:
    v1.set("inner")
    return v1.get(), a + b


print("ctx-run:", snap.run(inside, 3, b=4), "after:", v1.get(), "snap-val:", snap[v1])

try:
    snap.run(lambda: snap.run(lambda: 1))
except RuntimeError:
    print("reenter: RuntimeError")

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("ignore")
    warnings.warn_explicit("ignored warning", UserWarning, "test.py", 1)
    n_inner = len(warnings.filters)
print("warn-count:", len(caught), "filtered:", n_inner > 0)
