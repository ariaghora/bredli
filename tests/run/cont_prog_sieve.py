# sieve of Eratosthenes on a list of bools, primes collected into a list and summarised with slices
n = 100
is_prime: list[bool] = [True] * (n + 1)
is_prime[0] = False
is_prime[1] = False
i = 2
while i * i <= n:
    if is_prime[i]:
        j = i * i
        while j <= n:
            is_prime[j] = False
            j += i
    i += 1
primes: list[int] = []
for k in range(n + 1):
    if is_prime[k]:
        primes.append(k)
print(primes)
print(len(primes), sum(primes), primes[-1], primes[::5])
twins: list[tuple[int, int]] = []
for idx in range(len(primes) - 1):
    if primes[idx + 1] - primes[idx] == 2:
        twins.append((primes[idx], primes[idx + 1]))
print(twins)
