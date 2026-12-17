print("q start")
import p
from p import P_EARLY
print(P_EARLY, hasattr(p, "P_EARLY"), hasattr(p, "P_LATE"), getattr(p, "P_LATE", "none"))
try:
    print(p.P_LATE)
except AttributeError as e:
    t = str(e)
    print("AttributeError", t[:t.index(" (")])
try:
    from p import P_LATE
except ImportError as e:
    t = str(e)
    print("ImportError", t[:t.index(" (")])
Q_VALUE = P_EARLY + 10
print("q end")


def read_late() -> int:
    return p.P_LATE
