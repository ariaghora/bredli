# Differential test for asyncio.run, pickle, email.message, posix uid/isatty, PEP 649 __annotate__,
# non-descriptor metaclass __call__, static-class descriptor __set_name__, and inspect.signature on callables
import asyncio
import email.message
import functools
import inspect
import os
import pickle
import types


# 1. asyncio.run with @types.coroutine, code.replace, tasks, gather, Queue, Event
@types.coroutine
def yield_once():
    yield


async def run_async() -> tuple[list[int], int, bool]:
    ev = asyncio.Event()
    q: asyncio.Queue[int] = asyncio.Queue()

    async def producer() -> int:
        await asyncio.sleep(0)
        await yield_once()
        await q.put(10)
        await q.put(20)
        ev.set()
        return 30

    async def consumer() -> list[int]:
        await ev.wait()
        a = await q.get()
        b = await q.get()
        return [a, b]

    items, ret = await asyncio.gather(consumer(), producer())
    return items, ret, ev.is_set()


print("asyncio:", asyncio.run(run_async()))

# 2. pickle round-trip
data = {"nums": [1, 2, 3], "nested": (True, None, "abc", 3.5)}
print("pickle:", pickle.loads(pickle.dumps(data)) == data)

# 3. email.message
msg = email.message.EmailMessage()
msg["Subject"] = "Hello Canopy"
msg["From"] = "a@example.com"
msg["To"] = "b@example.com"
msg.set_content("Body text")
print("email:", msg["Subject"], msg.get_content().strip())

# 4. posix geteuid/getgid/getegid/isatty
print("ids_int:", isinstance(os.geteuid(), int), isinstance(os.getgid(), int), isinstance(os.getegid(), int))
print("isatty_bad:", os.isatty(-1))


# 5. PEP 649 __annotate__ on class
class AnnCls:
    pass


AnnCls.__annotate__ = lambda fmt: {"x": int, "y": str}  # type: ignore[attr-defined]
print("pep649:", AnnCls.__annotations__)


# 6. Non-descriptor metaclass __call__ = dict (TypedDict pattern)
class DictMeta(type):
    __call__ = dict  # type: ignore[assignment]


class MyTD(dict, metaclass=DictMeta):
    pass


print("metaclass_dict:", MyTD(a=1, b=2), type(MyTD(a=1)) is dict)


# 7. Descriptor __set_name__ on a static class and @cached_property
class NamedProp:
    def __set_name__(self, owner: type, name: str) -> None:
        self.attr_name = f"{owner.__name__}.{name}"

    def __get__(self, obj: object, objtype: type | None = None) -> str:
        return self.attr_name


class StaticHolder:
    color = NamedProp()


class CachedHolder:
    @functools.cached_property
    def computed(self) -> int:
        return 42


print("static_set_name:", StaticHolder().color)
ch = CachedHolder()
print("cached_prop:", ch.computed, ch.computed)


# 8. inspect.signature & getattr_static on callable instance
class CallableBox:
    def __call__(self, a: int, b: str = "ok") -> str:
        return f"{a}:{b}"


cb = CallableBox()
sig = inspect.signature(cb)
print("callable_sig:", str(sig), list(sig.parameters.keys()))
