print("dyn loaded")
real = 1


def __getattr__(name: str) -> int:
    if name == "dyn_value":
        return 42
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
