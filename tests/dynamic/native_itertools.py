import itertools
from itertools import accumulate, repeat, count, chain, compress, filterfalse, takewhile, dropwhile, starmap, islice, cycle


def mx(a, b):
    return a if a >= b else b


def pw(a, b):
    return a * b + a


def nxt(it):
    for v in it:
        return v
    return 'stop'


TEN = list(range(10))

print(list(accumulate([1, 2, 3, 4, 5])))
print(list(accumulate([1.5, 2, 3])))
print(list(accumulate([])))
print(list(accumulate([3, 1, 4, 1, 5], mx)))
print(list(accumulate([1, 2, 3], lambda a, b: a * b)))
print(list(accumulate(['a', 'b', 'c'])))

print(list(repeat('x', 3)), list(repeat(0, 0)), list(repeat(0, -2)))
r = repeat(7, 2)
print(nxt(r), nxt(r), nxt(r))
print(repr(repeat(5)), repr(repeat(5, 3)))
print(sum(repeat(2, 5)))

c = count(10)
print(nxt(c), nxt(c), nxt(c))
print(repr(count(5)), repr(count(5, 2)), repr(count(1.5, 0.5)))
print(list(islice(count(1, 3), 5)))
print(list(islice(count(0.5, 0.25), 4)))

print(list(chain([1, 2], (3,), 'ab', [])))
print(list(chain()))
print(list(chain.from_iterable([[1, 2], [3], []])))
print(list(itertools.chain.from_iterable(['xy', 'z'])))

print(list(compress('ABCDEF', [1, 0, 1, 0, 1, 1])))
print(list(compress(TEN, [1, 1])))
print(list(filterfalse(lambda x: x % 2, TEN)))
print(list(filterfalse(None, [0, 1, '', 'a', [], [0]])))
print(list(takewhile(lambda x: x < 5, [1, 4, 6, 4, 1])))
print(list(dropwhile(lambda x: x < 5, [1, 4, 6, 4, 1])))
print(list(starmap(pw, [(2, 5), (3, 2), (10, 3)])))
print(list(starmap(lambda a, b: a + b, [[1, 2], (3, 4)])))

print(list(islice('ABCDEFG', 2)))
print(list(islice('ABCDEFG', 2, 4)))
print(list(islice('ABCDEFG', 2, None)))
print(list(islice('ABCDEFG', 0, None, 2)))
print(list(islice('ABCDEFG', 1, 6, 3)))
print(list(islice('ABC', 10)))
print(list(islice('ABCDEFG', 5, 3)))
print(list(islice('ABCDEFG', None)))
it = count(0)
print(list(islice(it, 3)), list(islice(it, 3)), nxt(it))

cy = cycle('abc')
print([nxt(cy) for _ in TEN[:8]])
print(list(islice(cycle([1, 2]), 5)), list(cycle([])))

for x in accumulate(TEN[1:5]):
    print(x, end=' ')
print()
print(sum(accumulate(TEN[:5])), max(chain([3, 9], [4])), sorted(chain([3, 1], [2])))
print(list(zip(count(1), 'abc')))
for i, v in zip(count(), chain('ab', 'cd')):
    print(i, v)

for bad in [lambda: islice('abc', -1), lambda: islice('abc', 1, 2, 0), lambda: islice('abc', 'x'), lambda: count('a'), lambda: islice('abc'),
            lambda: islice('abc', 1, 2, 3, 4), lambda: repeat(1, 'x'), lambda: list(starmap(pw, [5])), lambda: compress([1]), lambda: list(chain(5))]:
    try:
        bad()
    except Exception as e:
        print(type(e).__name__, e)
