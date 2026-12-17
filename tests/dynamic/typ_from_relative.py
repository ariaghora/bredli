# was a reject test (F7: relative imports); a main file has no parent package, so CPython raises ImportError
try:
    from . import helper
except ImportError as e:
    print(type(e).__name__, e)
print(1)
