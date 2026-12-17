class Target:
    def __init__(self, v: int) -> None:
        self.v = v

    def kept_get(self, k: int) -> int:
        return self.v + k

    def kept_has(self) -> int:
        return self.v * 2

    def kept_set(self) -> str:
        return "orig"

    def kept_del(self) -> str:
        return "readonly_meth"

    def pruned_a(self) -> int:
        return 111

    def pruned_b(self) -> int:
        return 222


t = Target(7)
fn = getattr(t, "kept_get")
print(fn(5))
print(hasattr(t, "kept_has"), hasattr(t, "no_such_method"))
print(getattr(t, "missing", "fallback"))

setattr(t, "kept_set", "shadowed")
print(getattr(t, "kept_set"))
delattr(t, "kept_set")
print(getattr(t, "kept_set")())

try:
    delattr(t, "kept_del")
except AttributeError as e:
    print("delattr_err:", type(e).__name__)
