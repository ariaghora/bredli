try:
    import no_such_module_anywhere
except ImportError as e:
    print(type(e).__name__, e)
try:
    from no_such_module_anywhere import thing
except ModuleNotFoundError as e:
    print("MNF", e)
try:
    from . import sibling
except ImportError as e:
    print(type(e).__name__, e)
try:
    from .sibling import x
except ImportError as e:
    print(type(e).__name__, e)


def f() -> int:
    try:
        import another_missing
    except ImportError:
        return 1
    return 2


print(f())
print("before")
import finally_missing
print("never")
