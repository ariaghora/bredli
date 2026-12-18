# PEP 420 implicit namespace package (nested directories without __init__.py)
import ns_pkg
import ns_pkg.alpha
from ns_pkg.nested import beta

print(ns_pkg.__name__, ns_pkg.__package__)
print(ns_pkg.alpha.__name__, ns_pkg.alpha.__package__, ns_pkg.alpha.val)
print(beta.__name__, beta.__package__, beta.compute(7))
try:
    from ns_pkg import nonexistent
except ImportError as e:
    print("err:", e)
