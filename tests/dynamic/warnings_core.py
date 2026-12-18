# Differential test for native `_warnings` and unmodified CPython 3.15.3 `Lib/warnings.py`.
import _warnings
import warnings

# 1. _warnings exports & defaults
print("defaultaction:", _warnings._defaultaction)
print("oncereg:", type(_warnings._onceregistry).__name__, len(_warnings._onceregistry))
print("filters len:", len(_warnings.filters))
print("filters[0] action:", _warnings.filters[0][0], _warnings.filters[0][2].__name__)
print("ctx name:", _warnings._warnings_context.name)
print("warnings uses C warn:", warnings.warn == _warnings.warn, warnings.warn_explicit == _warnings.warn_explicit)

# 2. Lock and mutation hooks
_warnings._acquire_lock()
_warnings._filters_mutated_lock_held()
_warnings._release_lock()
try:
    _warnings._release_lock()
    print("unlock no err")
except RuntimeError:
    print("unlock RuntimeError")

# 3. catch_warnings(record=True) with simplefilter("always")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    warnings.warn("first msg", UserWarning)
    warnings.warn("second msg", DeprecationWarning)
    warnings.warn(RuntimeWarning("already instance"))
    print("recorded count:", len(w))
    for item in w:
        print(" ", item.category.__name__, str(item.message))

# 4. filterwarnings("error") turns matching warnings into exceptions
with warnings.catch_warnings():
    warnings.simplefilter("error", UserWarning)
    try:
        warnings.warn("boom", UserWarning)
        print("no error raised")
    except UserWarning as e:
        print("raised UserWarning:", str(e))

# 5. filterwarnings("ignore") suppresses matching warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    warnings.filterwarnings("ignore", message="skip.*")
    warnings.warn("skip this one", UserWarning)
    warnings.warn("keep this one", UserWarning)
    print("filtered:", [(x.category.__name__, str(x.message)) for x in w])

# 6. warn_explicit with registry deduplication ("default" vs "once")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("default")
    reg: dict[object, object] = {}
    warnings.warn_explicit("dup", UserWarning, "foo.py", 10, module="foo", registry=reg)
    warnings.warn_explicit("dup", UserWarning, "foo.py", 10, module="foo", registry=reg)
    warnings.warn_explicit("dup", UserWarning, "foo.py", 20, module="foo", registry=reg)
    print("default dedup:", [(x.lineno, str(x.message)) for x in w])

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("once")
    reg2: dict[object, object] = {}
    warnings.warn_explicit("onlyonce", UserWarning, "bar.py", 1, module="bar", registry=reg2)
    warnings.warn_explicit("onlyonce", UserWarning, "bar.py", 2, module="bar", registry=reg2)
    print("once dedup:", [(x.lineno, str(x.message)) for x in w])

# 7. Custom Warning subclass & bad category error
class MyWarning(UserWarning):
    pass

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    warnings.warn("custom", MyWarning)
    print("custom:", w[0].category.__name__, str(w[0].message))

try:
    warnings.warn("bad", int)  # type: ignore[arg-type]
    print("bad cat no err")
except TypeError:
    print("bad cat TypeError")

# 8. formatwarning
print("fmt:", warnings.formatwarning("hello", UserWarning, "a.py", 42, line="x = 1").strip())
