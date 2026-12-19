from importlib import import_module

__all__ = ["Widget"]
_CACHE: dict[str, object] = {}


def __getattr__(name: str) -> object:
    if name in _CACHE:
        return _CACHE[name]
    if name not in __all__:
        raise AttributeError(f"no attr {name}")
    mod = import_module("._sub", package=__name__)
    val = getattr(mod, name)
    _CACHE[name] = val
    return val
