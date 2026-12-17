# expect-exit: 1
# expect-stderr: NotImplementedError: replacing a class through globals() is not supported
# DIFFERS from CPython: a class replaced through a computed globals() key. CPython goes on and fails only where the old name is used
# again (here K() raises TypeError: 'int' object is not callable); the program's own uses of K are static calls in canopy, so the
# replacement aborts at the store. A store with a constant key is a compile error (tests/reject/globals_class_store_const_key.py).
class K:
    pass


n = ['K']
globals()[n[0]] = 5
print(K())
