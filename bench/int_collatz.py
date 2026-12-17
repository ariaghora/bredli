# integer loops: total Collatz steps for every start below 300000 (typed int, while and if, no containers)
def collatz_steps(n: int) -> int:
    steps: int = 0
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        steps += 1
    return steps


total: int = 0
longest: int = 0
for i in range(1, 300000):
    s: int = collatz_steps(i)
    total += s
    if s > longest:
        longest = s
print(total, longest)
