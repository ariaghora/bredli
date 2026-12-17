# lists and dicts: sieve of Eratosthenes into a list, then a dict counting last digits of the primes
N: int = 6000000
sieve: list[bool] = [True] * (N + 1)
sieve[0] = False
sieve[1] = False
i: int = 2
while i * i <= N:
    if sieve[i]:
        j: int = i * i
        while j <= N:
            sieve[j] = False
            j += i
    i += 1
primes: list[int] = []
for k in range(N + 1):
    if sieve[k]:
        primes.append(k)
digits: dict[int, int] = {}
for p in primes:
    d: int = p % 10
    if d in digits:
        digits[d] += 1
    else:
        digits[d] = 1
print(len(primes), primes[-1])
for d in range(10):
    if d in digits:
        print(d, digits[d])
