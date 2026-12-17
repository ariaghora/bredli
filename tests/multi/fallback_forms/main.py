# A module that imports one that does not exist, in every form of the try/except ImportError fallback: with and without
# `else:`, `from X import (a, b)`, `from X import *`, `import X`, `import X as y`, a dotted name, nested in an `if`. The body
# raises, so each `else:` is skipped and each handler runs, exactly as in python3. (A user file may do this: the module
# is missing in CPython too. A C module of CPython without a native core in a user file stays a compile error:
# reject_c_module, reject_c_module_fallback.)
import fb

print(fb.VALUE, fb.m4, fb.nonexistent)
try:
    import _nonexistent_c_mod
except ImportError as e:
    print("main:", e)
try:
    from _nonexistent_c_mod import *
except ImportError as e:
    print("main star:", e)
