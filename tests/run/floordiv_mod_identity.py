# Check a == (a // b) * b + a % b and the remainder sign over a grid of values
bad: int = 0
count: int = 0
sign_bad: int = 0
for a in range(-12, 13):
    for b in range(-5, 6):
        if b == 0:
            continue
        count += 1
        q = a // b
        r = a % b
        if q * b + r != a:
            bad += 1
        if r != 0 and (r < 0) != (b < 0):
            sign_bad += 1
        if b > 0 and not (0 <= r < b):
            sign_bad += 1
        if b < 0 and not (b < r <= 0 or r == 0):
            sign_bad += 1
print(count, bad, sign_bad)


def check(a: float, b: float) -> bool:
    return (a // b) * b + a % b == a


print(check(7.5, 2.0), check(-7.5, 2.0), check(7.5, -2.0), check(-7.5, -2.0))
