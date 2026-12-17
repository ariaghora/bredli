# A module that is imported by a module that is still running reads the names of that module: a name bound before the import is there, a name bound after
# it raises CPython's AttributeError (catchable; getattr with a default and hasattr see the name as missing).
print("cb start")
import ca


def show(label: str, e: Exception) -> None:
    text = str(e)
    print(label, type(e).__name__, text[:text.index(" (")], "consider renaming" in text)


print(ca.EARLY, getattr(ca, "EARLY", 0), hasattr(ca, "EARLY"))
try:
    print(ca.A_VALUE)
except AttributeError as e:
    show("attribute", e)
print(getattr(ca, "A_VALUE", "default"))
print(hasattr(ca, "A_VALUE"), hasattr(ca, "nothing_here"), getattr(ca, "nothing_here", 7))
try:
    x = getattr(ca, "A_VALUE")
except AttributeError as e:
    show("getattr", e)
try:
    ca.a_func(1 // 0)
except AttributeError as e:
    show("call", e)
try:
    y = ca.A_VALUE + 1
except AttributeError as e:
    show("sum", e)
try:
    z = ca.A_VALUE.upper()
except AttributeError as e:
    show("method", e)
try:
    w = ca.a_func(2)
except AttributeError as e:
    show("function", e)
try:
    v = getattr(ca, "nothing_here")
except AttributeError as e:
    show("missing", e)
g = lambda: ca.A_VALUE
B_VALUE = 2
print("cb end")


def late() -> int:
    return ca.A_VALUE + B_VALUE


def f() -> int:
    return g() + ca.a_func(1)
