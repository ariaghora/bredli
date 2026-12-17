from abc import ABC, abstractmethod


class NamedTag:
    seen: list[str] = []

    def __set_name__(self, owner, name):
        NamedTag.seen.append(owner.__name__ + "." + name)


class WithDescriptors:
    scale = 3
    tag = NamedTag()

    def __init__(self, v: int) -> None:
        self._v = v

    @property
    def val(self) -> int:
        return self._v

    @val.setter
    def val(self, x: int) -> None:
        self._v = x

    @classmethod
    def scaled(cls, n: int) -> int:
        return cls.scale * n

    @staticmethod
    def add(a: int, b: int) -> int:
        return a + b

    def unused_plain(self) -> int:
        return 999


wd = WithDescriptors(5)
print(wd.val, WithDescriptors.scaled(4), WithDescriptors.add(2, 3))
wd.val = 12
print(wd.val, NamedTag.seen)


# Custom metaclass inspecting namespace dict keys
class InspectMeta(type):
    def __new__(mcls, name, bases, ns):
        found = sorted(k for k in ns if not k.startswith("__"))
        ns["recorded_names"] = found
        return super().__new__(mcls, name, bases, ns)


class MetaTracked(metaclass=InspectMeta):
    def first(self) -> int:
        return 1

    def second_never_called(self) -> int:
        return 2


print("meta:", MetaTracked.recorded_names)


# Class decorator inspecting class attributes
def tag_methods(cls):
    cls.has_secret = hasattr(cls, "secret_method")
    return cls


@tag_methods
class Decorated:
    def secret_method(self) -> str:
        return "ok"


print("deco:", Decorated.has_secret)


# ABC with @abstractmethod concrete override (never called directly, only instantiated!)
class AbstractBase(ABC):
    @abstractmethod
    def must_implement(self) -> int:
        return 0


class ConcreteSub(AbstractBase):
    def must_implement(self) -> int:
        return 42

    def dead_extra(self) -> int:
        return 99


c = ConcreteSub()
print("abc ok:", type(c).__name__)