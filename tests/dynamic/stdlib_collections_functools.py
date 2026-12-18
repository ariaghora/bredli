import collections
import copy
import functools
import os
import shutil
import textwrap

c = collections.Counter("abracadabra")
print("Counter:", c.most_common(3), c["a"], c["z"])
od = collections.OrderedDict([("a", 1), ("b", 2), ("c", 3)])
od.move_to_end("a")
print("OrderedDict:", list(od.items()))
Pt = collections.namedtuple("Pt", ["x", "y"])
pt = Pt(3, 4)
print("namedtuple:", pt, pt.x, pt.y, pt._asdict())
dq = collections.deque([1, 2, 3], maxlen=3)
dq.append(4)
print("deque:", list(dq))
dd = collections.defaultdict(list)
dd["k"].append(10)
print("defaultdict:", dict(dd))

print("reduce:", functools.reduce(lambda a, b: a + b, [1, 2, 3, 4], 10))
add5 = functools.partial(lambda a, b: a + b, 5)
print("partial:", add5(7))


@functools.lru_cache(maxsize=4)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


print("lru_cache:", fib(10), fib.cache_info().currsize)

print("wrap:", textwrap.wrap("the quick brown fox jumps over the lazy dog", width=15))
print("dedent:", repr(textwrap.dedent("    hello\n      world\n")))
print("indent:", repr(textwrap.indent("a\nb\n", "> ")))

orig = {"a": [1, 2], "b": {"c": 3}}
dc = copy.deepcopy(orig)
dc["a"].append(99)
print("deepcopy:", orig["a"], dc["a"])

os.mkdir("canopy_shutil_tmp")
with open("canopy_shutil_tmp/a.txt", "w", encoding="utf-8") as f:
    f.write("copied")
shutil.copyfile("canopy_shutil_tmp/a.txt", "canopy_shutil_tmp/b.txt")
with open("canopy_shutil_tmp/b.txt", "r", encoding="utf-8") as f:
    print("shutil:", f.read())
shutil.rmtree("canopy_shutil_tmp")
print("shutil cleaned:", os.path.exists("canopy_shutil_tmp"))
