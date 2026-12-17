# collatz: longest chain starting below 3000 and largest value reached
def steps(n: int) -> int:
    c: int = 0
    while n != 1:
        if n % 2 == 0:
            n //= 2
        else:
            n = 3 * n + 1
        c += 1
    return c


def peak(n: int) -> int:
    best: int = n
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        if n > best:
            best = n
    return best


print(steps(1), steps(2), steps(7), steps(27), steps(97))
print(peak(1), peak(7), peak(27), peak(97))
best_n: int = 1
best_len: int = 0
best_peak_n: int = 1
best_peak: int = 1
for n in range(1, 3000):
    s: int = steps(n)
    if s > best_len:
        best_len = s
        best_n = n
    p: int = peak(n)
    if p > best_peak:
        best_peak = p
        best_peak_n = n
print('longest chain below 3000:', best_n, 'with', best_len, 'steps')
print('highest peak below 3000:', best_peak_n, 'reaches', best_peak)
n2: int = 27
out: str = ''
while n2 != 1 and len(out) < 60:
    out += str(n2) + ' '
    n2 = n2 // 2 if n2 % 2 == 0 else 3 * n2 + 1
print(out)
