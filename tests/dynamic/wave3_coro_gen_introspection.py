# Wave 3: coroutine.__await__(), gi_*/cr_*/ag_* attributes, and co_flags.
import collections.abc


def gen_fn(x):
    yield x
    return x + 1


async def coro_inner():
    return 42


async def coro_fn():
    return await coro_inner()


async def agen_fn():
    yield 1


class Methods:
    def m_gen(self):
        yield 1

    async def m_coro(self):
        return 2

    async def m_agen(self):
        yield 3


def make_closures(bias):
    def cg():
        yield bias

    async def cc():
        return bias

    async def cag():
        yield bias

    return cg, cc, cag


cg, cc, cag = make_closures(7)

# co_flags bits: CO_GENERATOR=0x20, CO_COROUTINE=0x80, CO_ASYNC_GENERATOR=0x200
print(
    "flags_top:",
    bool(getattr(gen_fn, "__code__").co_flags & 0x20),
    bool(getattr(coro_fn, "__code__").co_flags & 0x80),
    bool(getattr(agen_fn, "__code__").co_flags & 0x200),
)
print(
    "flags_excl:",
    bool(getattr(gen_fn, "__code__").co_flags & 0x80),
    bool(getattr(coro_fn, "__code__").co_flags & 0x20),
    bool(getattr(agen_fn, "__code__").co_flags & 0x80),
)
print(
    "flags_meth:",
    bool(getattr(Methods.m_gen, "__code__").co_flags & 0x20),
    bool(getattr(Methods.m_coro, "__code__").co_flags & 0x80),
    bool(getattr(Methods.m_agen, "__code__").co_flags & 0x200),
)
print(
    "flags_closure:",
    bool(getattr(cg, "__code__").co_flags & 0x20),
    bool(getattr(cc, "__code__").co_flags & 0x80),
    bool(getattr(cag, "__code__").co_flags & 0x200),
)

# Generator attributes & yield from
g = gen_fn(5)
print(
    "g_init:",
    g.__name__,
    g.__qualname__,
    g.gi_running,
    g.gi_suspended,
    g.gi_state,
    g.gi_frame is not None,
    g.gi_code.co_name,
    bool(g.gi_code.co_flags & 0x20),
    g.gi_yieldfrom,
)
print("g_step:", next(g), g.gi_state, g.gi_suspended)
g.close()
print("g_closed:", g.gi_state, g.gi_frame is None)


def sub_g():
    yield "sub"


def outer_g(s):
    yield from s


sg = sub_g()
og = outer_g(sg)
print("og_step:", next(og), og.gi_yieldfrom == sg, og.gi_suspended)
og.close()
print("og_closed:", og.gi_yieldfrom, og.gi_frame is None)

# Coroutine __await__ & cr_* attributes
c = coro_fn()
print(
    "c_init:",
    c.__name__,
    c.__qualname__,
    c.cr_running,
    c.cr_suspended,
    c.cr_state,
    c.cr_frame is not None,
    c.cr_code.co_name,
    bool(c.cr_code.co_flags & 0x80),
    c.cr_await,
    c.cr_origin,
)
print("c_abc:", isinstance(c, collections.abc.Coroutine), isinstance(c, collections.abc.Awaitable))
aw = getattr(c, "__await__")()
print("c_await_wrap:", type(aw).__name__, iter(aw) == aw)
try:
    next(aw)
except StopIteration as e:
    print("c_done:", e.value, c.cr_state, c.cr_frame is None)


class Tick:
    def __await__(self):
        yield "tick"
        return 99


async def wait_tick(t):
    return await t


tk = Tick()
wt = wait_tick(tk)
print("wt_step:", wt.send(None), wt.cr_await is not None, wt.cr_suspended)
try:
    wt.send(None)
except StopIteration as e:
    print("wt_done:", e.value, wt.cr_await, wt.cr_state)

# Async generator attributes
ag = agen_fn()
print(
    "ag_init:",
    ag.__name__,
    ag.__qualname__,
    ag.ag_running,
    ag.ag_suspended,
    ag.ag_state,
    ag.ag_frame is not None,
    ag.ag_code.co_name,
    bool(ag.ag_code.co_flags & 0x200),
    ag.ag_await,
)

# __name__ / __qualname__ setters
ng = gen_fn(1)
k_name = "__name__"
k_qual = "__qualname__"
setattr(ng, k_name, "renamed_g")
setattr(ng, k_qual, "Box.renamed_g")
print("renamed:", ng.__name__, ng.__qualname__)
ng.close()
