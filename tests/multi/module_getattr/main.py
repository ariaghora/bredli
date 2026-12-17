import dyn
from dyn import dyn_value, real

print(dyn.real, dyn.dyn_value, dyn_value, real)
try:
    print(dyn.other)
except AttributeError as e:
    print("AttributeError:", e)
try:
    from dyn import other2
except ImportError as e:
    print("ImportError:", type(e).__name__, e)
