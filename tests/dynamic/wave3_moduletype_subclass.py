# Wave 3: runtime subclassing of types.ModuleType, __getattribute__, and __class__ swap.
import types


class PlainSubMod(types.ModuleType):
    pass


p = PlainSubMod("plain_sub", "plain doc")
print(
    "plain:",
    p.__name__,
    p.__doc__,
    p.__package__,
    isinstance(p, types.ModuleType),
    isinstance(p, PlainSubMod),
)


class CustomSubMod(types.ModuleType):
    def __init__(self, name, extra=10):
        super().__init__(name, "custom doc")
        self.extra = extra

    def __getattr__(self, attr):
        if attr == "computed":
            return self.extra * 2
        raise AttributeError(attr)


cm = CustomSubMod("custom_sub", 21)
print("custom:", cm.__name__, cm.__doc__, cm.extra, cm.computed)
print("custom_dir:", "extra" in dir(cm), "__name__" in dir(cm))
try:
    _ = cm.missing_attr
except AttributeError:
    print("custom_missing: AttributeError")

# _LazyModule pattern: __class__ swap + __getattribute__ restoring ModuleType
k_cls = "__class__"
k_getatt = "__getattribute__"
k_setatt = "__setattr__"


class LazyMod(types.ModuleType):
    def __getattribute__(self, attr):
        getattr(object, k_setatt)(self, k_cls, types.ModuleType)
        self.reified = True
        return getattr(object, k_getatt)(self, attr)


lm = types.ModuleType("lazy_mod")
lm.answer = 42
setattr(lm, k_cls, LazyMod)
print("lazy_before:", type(lm).__name__, isinstance(lm, types.ModuleType))
ans = lm.answer
print("lazy_after:", ans, lm.reified, type(lm).__name__)
