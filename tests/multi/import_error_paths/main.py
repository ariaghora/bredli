# The ImportError text of a name a module does not have shows the absolute path of the module file (symlinks resolved), as CPython prints it:
# a plain module, a package, a submodule, a module of CPython's Lib, and a package that imports itself while it is still running.
import plain
import pkg
import pkg.sub

try:
    from plain import nope
except ImportError as e:
    print("plain:", e)
try:
    from pkg import nope
except ImportError as e:
    print("package:", e)
try:
    from pkg.sub import nope
except ImportError as e:
    print("submodule:", e)
try:
    from bisect import nope
except ImportError as e:
    print("lib:", e)
print(plain.x, pkg.y, pkg.sub.z)
