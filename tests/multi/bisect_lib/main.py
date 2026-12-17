# CPython's own Lib/bisect.py, unmodified, on top of the native core _bisect (C in CPython): `from _bisect import *` at the end of bisect.py
# replaces the pure-Python functions with the accelerator, as in CPython. The error cases call _bisect directly and compare with python3.
import bisect as bs
import _bisect as nb
from bisect import bisect_left as bl, insort_right
from bisect import *

data = [10, 20, 30, 40, 50]
print(bs.bisect(data, 25), bs.bisect_right(data, 30), bs.bisect_left(data, 30))
print(bl(data, 5), bl(data, 55), bisect_right(data, 40), bisect(data, 40))
print(bs.bisect(data, 25, 1, 3), bs.bisect_left(data, 30, hi=2))
insort_right(data, 35)
bs.insort(data, 5)
insort_left(data, 30)
print(data)
words = ["apple", "fig", "banana", "kiwi"]
words.sort(key=lambda w: len(w))
print(bs.bisect_left(words, 4, key=lambda w: len(w)))
bs.insort(words, "plum", key=lambda w: len(w))
print(words)
print(bs.bisect(data, 31, key=lambda v: v))
print(bs.bisect_left == nb.bisect_left, bs.bisect_right == nb.bisect_right, bs.insort_left == nb.insort_left, bs.insort == nb.insort_right)

L = [1, 3, 5, 7]


class Seq:
    def __len__(self) -> int:
        return 3

    def __getitem__(self, i: int) -> int:
        print("getitem", i)
        return [1, 2, 3][i]


class NoLen:
    def __getitem__(self, i: int) -> int:
        return i


class Idx:
    def __index__(self) -> int:
        return 1


def case(label, f):
    try:
        print(label, "->", repr(f()))
    except Exception as e:
        print(label, "!!", type(e).__name__, "|", e)


case('neg lo kw', lambda: nb.bisect_left(L, 3, lo=-1))
case('neg lo pos', lambda: nb.bisect_right(L, 3, -1))
case('neg lo insort', lambda: nb.insort_left(L[:], 3, -1))
case('hi -1', lambda: nb.bisect_left(L, 3, 0, -1))
case('hi none', lambda: nb.bisect_left(L, 3, 0, None))
case('hi too big', lambda: nb.bisect_left(L, 3, 0, 100))
case('lo too big', lambda: nb.bisect_left(L, 3, 100))
case('lo > hi', lambda: nb.bisect_left(L, 3, 3, 2))
case('no args', lambda: nb.bisect_left())
case('one arg', lambda: nb.bisect_left(L))
case('five positional', lambda: nb.bisect_left(L, 3, 0, 4, None))
case('unexpected keyword', lambda: nb.bisect_left(L, 3, foo=1))
case('lo twice', lambda: nb.bisect_left(L, 3, 0, lo=1))
case('a twice', lambda: nb.bisect_left(L, 3, a=1))
case('x missing, a by name', lambda: nb.bisect_left(a=L))
case('x by name', lambda: nb.bisect_left(L, x=3))
case('key by name', lambda: nb.bisect_left(L, 3, 0, 4, key=None))
case('key function', lambda: nb.bisect_left(L, 6, key=lambda v: v * 2))
case('key insort', lambda: nb.insort_left(L[:], 6, key=lambda v: v * 2))
case('lo str', lambda: nb.bisect_left(L, 3, "a"))
case('lo float', lambda: nb.bisect_left(L, 3, 1.0))
case('lo bool', lambda: nb.bisect_left(L, 3, True))
case('lo None', lambda: nb.bisect_left(L, 3, None))
case('lo __index__', lambda: nb.bisect_left(L, 3, Idx()))
case('hi str', lambda: nb.bisect_left(L, 3, 0, "a"))
case('hi float', lambda: nb.bisect_left(L, 3, 0, 1.5))
case('not a sequence int', lambda: nb.bisect_left(5, 3))
case('not a sequence None', lambda: nb.bisect_left(None, 3))
case('not a sequence dict', lambda: nb.bisect_left({1: 2}, 3))
case('not a sequence set', lambda: nb.bisect_left({1, 2}, 3, 0, 1))
case('str', lambda: nb.bisect_left("abc", "b"))
case('tuple', lambda: nb.bisect_right((1, 2, 3), 2))
case('compare error left', lambda: nb.bisect_left([1, "a"], 3))
case('compare error right', lambda: nb.bisect_right([1, 2], "a"))
case('insort tuple', lambda: nb.insort_left((1, 2), 3))
case('insort str', lambda: nb.insort_right("ab", "c"))
case('insort result', lambda: nb.insort_left(L[:], 4))
case('key not callable', lambda: nb.bisect_left(L, 3, key=5))
case('key raises', lambda: nb.bisect_left(L, 3, key=lambda v: 1 // 0))
case('key as 5th positional', lambda: nb.bisect_left(L, 3, 0, 4, lambda v: v))
case('custom sequence', lambda: nb.bisect_left(Seq(), 2))
case('no __len__', lambda: nb.bisect_left(NoLen(), 2))
case('no __len__, hi given', lambda: nb.bisect_left(NoLen(), 2, 0, 5))
