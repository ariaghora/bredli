import sys
import sib

print("fb start")
try:
    from _nonexistent_c_mod import (alpha, beta)
except ImportError as e:
    print("except 1:", type(e).__name__, e)
    alpha = 1
    beta = 2
else:
    print("else 1")
try:
    from _nonexistent_c_mod import *
except ImportError as e:
    print("except 2:", e)
else:
    from _nonexistent_c_mod import __doc__
    print("else 2")
try:
    import _nonexistent_c_mod
except ModuleNotFoundError as e:
    print("except 3:", e)
    nonexistent = None
else:
    print("else 3")
    nonexistent = _nonexistent_c_mod
if len(sys.argv) >= 0:
    try:
        import _nonexistent_c_mod as m4
    except ImportError:
        print("except 4")
        m4 = None
    else:
        print("else 4")
try:
    import _nonexistent_c_mod.sub
except ImportError as e:
    print("except 5:", e)
try:
    import sib as s2
except ImportError:
    print("never")
else:
    print("else 6: the body imported", s2.NAME)
try:
    import _nonexistent_c_mod
    print("never: after a failed import")
except ImportError:
    print("except 7")
else:
    print("else 7")
finally:
    print("finally 7")
VALUE = alpha + beta
