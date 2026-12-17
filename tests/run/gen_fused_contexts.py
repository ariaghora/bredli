# fused generator expressions in nested, conditional and function contexts
def g(x: int) -> int:
    print("visit", x)
    return x


print(sum(sum(y for y in range(x)) for x in range(5)))
print([sum(y for y in range(x)) for x in range(4)])
print(max(max(y for y in range(x + 1)) for x in range(4)), min(min(y + x for y in range(3)) for x in range(3)))
flag = len([1, 2]) == 2
print(sum(g(x) for x in [1, 2]) if flag else 0, 0 if flag else sum(g(x) for x in [9]))
print(flag and any(g(x) > 2 for x in [3, 4]), (not flag) and any(g(x) > 0 for x in [9]))
print(sum(x > 1 for x in [1, 2, 3]), sum(True for _ in range(3)), sum(x for x in [True, False, True]))
print(sum(x for x in [1, 2, 0.5, 3, 0.25]), sum(x for x in [1e100, 1.0, -1e100]), sum(x * 0.1 for x in range(10)))
print(sum(x for x in [0.5, 1, 2]), sum(i if i % 2 else i / 2 for i in range(6)))
print(min(s for s in ["b", "a", "c"]), max(s for s in ["b", "a", "c"]), max(len(w) for w in ["a", "bbb", "cc"]))
print(min(x * 1.5 for x in [3, 1, 2]), max(x * 1.0 for x in [3, 1, 2]), min(x for x in [2, 1.0, 1]))
print(min((x for x in [3, 1, 2]), key=lambda v: -v), max((x for x in ["bb", "a", "ccc"]), key=len), max((x for x in [-3, 2]), key=abs))
print(sorted(set(x % 3 for x in range(10))), len(frozenset(x for x in "hello")), sorted(x * x for x in [3, -1, 2]))
words = ["apple", "fig", "kiwi"]
print(f"{sum(len(w) for w in words)} {max(len(w) for w in words)} {any(w == 'fig' for w in words)}")
print(", ".join(sorted(w.upper() for w in words)), [w for w in words if sum(1 for c in w if c == "i") > 1])
def squares(n: int) -> int:
    return sum(i * i for i in range(n))


print(squares(4), squares(0))
counts = {w: sum(1 for c in w if c in "aeiou") for w in words}
print(counts)
print(max((len(w) for w in words), default=0), min((x for x in [5, 4]), default=-1), max((x for x in range(0)), default=None))
