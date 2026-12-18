# __import__ builtin: resolves loaded modules in sys.modules / native cores, raises ModuleNotFoundError otherwise
import builtins
import itertools

m1 = __import__("itertools")
print("mod:", m1 is itertools, m1.__name__)

m2 = builtins.__import__("itertools", fromlist=("chain",))
print("bi_mod:", m2 is itertools)

try:
    __import__("no_such_nonexistent_module_xyz")
except ModuleNotFoundError as e:
    print("missing:", type(e).__name__, str(e))

try:
    __import__("no_such_nonexistent_module_xyz", fromlist=("x",))
except ImportError as e:
    print("missing_ie:", isinstance(e, ModuleNotFoundError), str(e))

try:
    __import__(123)
except TypeError as e:
    print("bad_type:", str(e))

try:
    __import__("itertools", level=-1)
except ValueError as e:
    print("bad_level:", str(e))
