# memoisation with a module-level dict used inside functions; Collatz lengths with a cache
memo: dict[int, int] = {}


def fib(n: int) -> int:
    if n < 2:
        return n
    if n in memo:
        return memo[n]
    r = fib(n - 1) + fib(n - 2)
    memo[n] = r
    return r


cache: dict[int, int] = {1: 1}


def collatz(n: int) -> int:
    if n in cache:
        return cache[n]
    nxt = n // 2 if n % 2 == 0 else 3 * n + 1
    r = 1 + collatz(nxt)
    cache[n] = r
    return r


print(fib(50), len(memo))
print([fib(i) for i in range(15)])
best = 1
best_len = 1
for i in range(1, 300):
    c = collatz(i)
    if c > best_len:
        best = i
        best_len = c
print(best, best_len, len(cache))
print(list(memo.keys())[:5], list(cache.values())[:5])
