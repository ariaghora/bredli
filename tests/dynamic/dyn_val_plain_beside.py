def mix(v):
    n: int = 3
    f: float = 0.5
    s: str = 'ab'
    n = n * 2 + 1
    f = f + n
    s = s * 2
    return [v, n, f, s]


print(mix(1))
print(mix('x'))
print(mix(None))
total = 0
for i in range(5):
    total += i
print(total, mix([total])[1])
