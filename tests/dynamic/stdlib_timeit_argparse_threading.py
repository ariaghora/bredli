import argparse
import gettext
import os
import shutil
import sys
import threading
import timeit


# timeit (including cross-module itertools access)
t1 = timeit.timeit("sum(range(10))", number=50)
t2 = timeit.timeit(lambda: sum(range(10)), number=50)
rep = timeit.repeat("x = 2 + 3", repeat=3, number=20)
print("timeit:", type(t1).__name__, type(t2).__name__, len(rep), t1 >= 0.0, t2 >= 0.0)

# argparse + subparsers (exercises super(cls, self) as value + os.terminal_size + gettext)
p = argparse.ArgumentParser(prog="tool")
p.add_argument("-n", "--num", type=int, default=5)
p.add_argument("--flag", action="store_true")
sub = p.add_subparsers(dest="cmd")
sp = sub.add_parser("run")
sp.add_argument("target")
ns = p.parse_args(["-n", "42", "--flag", "run", "alpha"])
print("argparse:", ns.num, ns.flag, ns.cmd, ns.target)

# os.terminal_size + shutil.get_terminal_size
ts = os.terminal_size((120, 40))
c, l = ts
print("ts:", ts, ts.columns, ts.lines, c, l, isinstance(ts, tuple), len(ts))
gts = shutil.get_terminal_size((80, 24))
print("gts:", isinstance(gts, os.terminal_size), gts.columns > 0, gts.lines > 0)

# gettext NullTranslations
nt = gettext.NullTranslations()
print("gettext:", nt.gettext("hello"), nt.ngettext("cat", "cats", 2))

# sys trace/profile hooks + prefixes
print("sys:", isinstance(sys.prefix, str), isinstance(sys.base_prefix, str), sys.gettrace() is None)
fn = lambda f, e, a: None
sys.settrace(fn)
print("trace:", sys.gettrace() is fn)
sys.settrace(None)
print("trace_reset:", sys.gettrace() is None)

# threading primitives
lk = threading.Lock()
with lk:
    rlk = threading.RLock()
    with rlk:
        with rlk:
            ev = threading.Event()
            ev.set()
            loc = threading.local()
            loc.v = 99
            print("threading:", ev.is_set(), loc.v, threading.current_thread().name, threading.active_count())
