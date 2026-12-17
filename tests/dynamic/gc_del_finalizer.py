# GC stress test: __del__ finalizers (cycles, resurrection without double-finalization,
# ignored exceptions, inheritance, runtime classes, and at-exit module-global finalizer).

def churn():
    acc = 0
    for _ in range(15):
        tmp = [[j] for j in range(1000)]
        acc += len(tmp)
    for i in range(50000):
        s = "x" * 200
        acc += len(s)
    return acc


# 1. Resurrection must never invoke __del__ twice on the same instance.
saved = []
res_calls = 0


class Resurrect:
    def __init__(self, v):
        self.v = v

    def __del__(self):
        global res_calls
        res_calls += 1
        saved.append(self)


def make_res():
    r = Resurrect(42)
    return r.v


v0 = make_res()
churn()
after_first = res_calls
saved.clear()
churn()
after_second = res_calls
print("resurrect", v0, after_first == 1, after_second == 1)


# 2. Reference cycles defining __del__ are collected and finalized at most once per object.
cyc_calls = 0


class Cyc:
    def __init__(self, k):
        self.k = k
        self.peer = None

    def __del__(self):
        global cyc_calls
        cyc_calls += 1


def make_cycles():
    for i in range(1500):
        a = Cyc(i)
        b = Cyc(i + 1)
        a.peer = b
        b.peer = a


make_cycles()
churn()
print("cycles", cyc_calls > 2000, cyc_calls <= 3000)


# 3. Exceptions raised inside __del__ are caught and do not abort allocation or caller.
bad_calls = 0


class BadDel:
    def __del__(self):
        global bad_calls
        bad_calls += 1
        raise RuntimeError("ignored in __del__")


def make_bad():
    for i in range(50):
        b = BadDel()


make_bad()
churn()
print("bad_del", bad_calls > 0)


# 4. Inherited __del__ and local runtime-class __del__.
tags = []


class Base:
    def __init__(self, tag):
        self.tag = tag

    def __del__(self):
        tags.append(self.tag)


class Sub(Base):
    pass


def make_sub_and_local():
    class LocalDel:
        def __init__(self, tag):
            self.tag = tag

        def __del__(self):
            tags.append(self.tag)

    s = Sub("sub_ok")
    l = LocalDel("local_ok")
    return s.tag, l.tag


_ = make_sub_and_local()
churn()
print("inherit_local", "sub_ok" in tags, "local_ok" in tags)


# 5. Module-global instance finalized at interpreter shutdown (same order in CPython and canopy).
class AtExit:
    def __init__(self, msg):
        self.msg = msg

    def __del__(self):
        print(self.msg)


global_exit_obj = AtExit("exit_finalizer_ran")
