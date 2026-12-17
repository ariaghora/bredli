# A method with keyword-only parameters whose defaults are names and lists (CPython's own Lib/_py_warnings.py has `catch_warnings.__init__` like this).
# The `__dict__` below makes every class of this file a class created at run time, whose methods are closures.
class K:
    def __init__(self, *, record=False, module=None, category=Warning, extra=[1, 2]):
        self.record = record
        self.module = module
        self.category = category
        self.extra = extra


k = K(record=True)
print(k.record, k.module, k.category.__name__, k.extra)
a = K()
b = K()
a.extra.append(3)
print(b.extra)
print(K.__dict__ is not None)
