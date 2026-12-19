import sys
from types import ModuleType

PUBLIC_VAL = 123


class _AutoMod(ModuleType):
    def __getattr__(self, name: str) -> object:
        if name == "DYNAMIC_THING":
            return f"made:{self.PUBLIC_VAL}"
        raise AttributeError(name)


oldmod = sys.modules[__name__]
newmod = _AutoMod(__name__)
newmod.__dict__.update(oldmod.__dict__)
sys.modules[__name__] = newmod
del newmod.newmod
del newmod.oldmod
