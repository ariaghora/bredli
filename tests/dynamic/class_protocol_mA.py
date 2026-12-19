# Differential test for posix uid/isatty, PEP 649 __annotate__, metaclass __call__ = dict,
# static-class descriptor __set_name__, @cached_property, and inspect.signature on callable instances
import functools
import inspect
import os

print("ids_int:", isinstance(os.geteuid(), int), isinstance(os.getgid(), int), isinstance(os.getegid(), int))
print("isatty_bad:", os.isatty(-1))

AnnCls = type("AnnCls", (), {"__annotate__": lambda fmt: {"x": int, "y": str}})
print("pep649:", AnnCls.__annotations__)


class DictMeta(type):
    __call__ = dict  # type: ignore[assignment]


class MyTD(dict, metaclass=DictMeta):
    pass


print("metaclass_dict:", MyTD(a=1, b=2), type(MyTD(a=1)) is dict)


class NamedProp:
    def __set_name__(self, owner: type, name: str) -> None:
        self.attr_name = f"{owner.__name__}.{name}"

    def __get__(self, obj: object, objtype: type | None = None) -> str:
        return self.attr_name


class StaticHolder:
    color = NamedProp()


class CachedHolder:
    @functools.cached_property
    def computed(self) -> int:
        return 42


print("static_set_name:", StaticHolder().color)
ch = CachedHolder()
print("cached_prop:", ch.computed, ch.computed)


class CallableBox:
    def __call__(self, a: int, b: str = "ok") -> str:
        return f"{a}:{b}"


cb = CallableBox()
sig = inspect.signature(cb)
print("callable_sig:", str(sig), list(sig.parameters.keys()))
