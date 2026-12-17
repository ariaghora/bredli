# a program in the shape of the real test inputs
def collatz_steps(n: int) -> int:
    steps = 0
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        steps += 1
    return steps


best = 0
best_n = 1
for i in range(1, 1000):
    s = collatz_steps(i)
    if s > best:
        best = s
        best_n = i
print("longest chain under 1000:", best_n, "with", best, "steps", sep=" ", end="!\n")
print(-7 // 2, -7 % 2, 7 / 2, 2 ** 10, 1_000 * 3.5e-2)
