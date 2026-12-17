# set and dict comprehensions (single and tuple targets, filters, nested loops)
squares = {x * x for x in range(10)}
print(squares)
evens = {x for x in range(30) if x % 2 == 0}
print(evens)
pairs = {(a, b) for a in range(3) for b in range(3) if a != b}
print(sorted(pairs), len(pairs))
mod = {x % 7 for x in range(100)}
print(mod)
words = ['a', 'b', 'a', 'c']
print(sorted({w for w in words}))
d = {x: x * x for x in range(6)}
print(d)
d2 = {k: v for k, v in [(1, 'one'), (2, 'two'), (3, 'three')]}
print(d2)
d3 = {i: j for i, j in enumerate(['x', 'y', 'z'])}
print(d3)
d4 = {w: len(w) for w in ['one', 'three', 'five', 'one']}
print(d4)
d5 = {k: v for k, v in zip([1, 2, 3], [4, 5, 6]) if k != 2}
print(d5)
inverse = {v: k for k, v in d4.items()}
print(inverse)
n = 5
print({n * i for i in range(4)}, {i: n for i in range(3)})
s2 = {a + b for a, b in [(1, 2), (3, 4), (2, 1)]}
print(s2)
print({x for x in {1, 2, 3}}, {x: x for x in {5, 6}})
print(len({x for x in range(1000)}), sum({x % 10 for x in range(100)}))
