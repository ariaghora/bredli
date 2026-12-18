# Wave 3: sys.get_asyncgen_hooks / set_asyncgen_hooks / is_finalizing.
import atexit
import gc
import sys

print("normal_finalizing:", sys.is_finalizing())

h0 = sys.get_asyncgen_hooks()
print("h0_repr:", repr(h0))
print("h0_fields:", h0.firstiter, h0.finalizer, len(h0), h0[0], h0[1], isinstance(h0, tuple))
print("h0_meta:", h0.n_fields, h0.n_sequence_fields, h0.n_unnamed_fields)

events = []


def fi(ag):
    events.append(("firstiter", ag.__name__, ag.ag_running, ag.ag_state))


def fin(ag):
    events.append(("finalizer", ag.__name__, ag.ag_running, ag.ag_state))


sys.set_asyncgen_hooks(firstiter=fi)
h1 = sys.get_asyncgen_hooks()
print("after_fi:", h1.firstiter is fi, h1.finalizer is None)

sys.set_asyncgen_hooks(finalizer=fin)
h2 = sys.get_asyncgen_hooks()
print("after_fin:", h2.firstiter is fi, h2.finalizer is fin)


async def sample_ag():
    yield 10
    yield 20


def run_open_ag():
    ag = sample_ag()
    an = ag.__anext__()
    try:
        an.send(None)
    except StopIteration as e:
        print("ag_yielded:", e.value)
    an = None
    ag = None


run_open_ag()
gc.collect()
print("events:", events)

# Partial clear and restore via unpacking *h0
sys.set_asyncgen_hooks(firstiter=None)
h3 = sys.get_asyncgen_hooks()
print("cleared_fi:", h3.firstiter is None, h3.finalizer is fin)
sys.set_asyncgen_hooks(*h0)
print("restored:", repr(sys.get_asyncgen_hooks()))

# Error validation
for fn in (lambda: sys.set_asyncgen_hooks(123), lambda: sys.set_asyncgen_hooks(finalizer="bad")):
    try:
        fn()
    except TypeError as e:
        print("hook_err:", e)


def on_exit():
    print("atexit_finalizing:", sys.is_finalizing())


atexit.register(on_exit)


class ShutdownCheck:
    def __del__(self, _fin=sys.is_finalizing, _write=sys.stdout.write):
        _write("del_finalizing: " + ("True\n" if _fin() else "False\n"))


_keep_for_shutdown = ShutdownCheck()
