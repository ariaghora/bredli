# was a reject test (F7: packages are supported); with no pkg folder next to this file python3 raises ModuleNotFoundError too
try:
    import pkg.mod
except ImportError as e:
    print(type(e).__name__, e)
print(1)
