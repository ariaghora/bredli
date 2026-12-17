y = 2
try:
    from . import nope
except ImportError as e:
    print("self import:", e)
try:
    from .sub import nope2
except ImportError as e:
    print("relative submodule:", e)
