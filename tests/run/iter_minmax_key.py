# min / max with key= and default=: first of equal keys wins, one iterable or several arguments
words: list[str] = ["bb", "aa", "c", "d", "ee"]
empty: list[int] = []
print(min(words, key=len), max(words, key=len), min(words, key=lambda w: w[::-1]), max(words, key=lambda w: w[::-1]))
print(min(words, key=None), max(words, key=None))
print(min([3, -5, 2], key=abs), max([3, -5, 2], key=abs), min(3, -5, 2, key=abs), max(3, -5, 2, key=abs))
print(min("héllo", key=lambda c: -ord(c)), max((4, 1, 8), key=lambda v: v % 5), max({"a": 3, "b": 9}, key=lambda k: -ord(k)))
print(min(empty, default=-1), max(empty, default="none"), min([4], default=0), max(words, default="z", key=len))
print(min(empty, key=abs, default=None), min(range(5), key=lambda v: (v - 2) ** 2), max(range(5), key=lambda v: (v - 2) ** 2))
print(min(words, key=str), max([[1, 2], [3]], key=len), min([1.5, 2, True], key=lambda v: -v))
print(max((w for w in words), key=len), min((len(w), w) for w in words), max(words, key=len) + "!")
print(min(1, 2, key=lambda v: -v), max("a", "bb", "ccc", key=len))
pairs: list[tuple[str, int]] = [("x", 3), ("y", 1), ("z", 3)]
print(max(pairs, key=lambda t: t[1]), min(pairs, key=lambda t: t[1]), min(enumerate(words), key=lambda t: len(t[1])))
