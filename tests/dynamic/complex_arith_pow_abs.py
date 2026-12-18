# Differential test: complex arithmetic, pow, abs, Value mixed operations, overflow/ZeroDivisionError

a = 1 + 2j
b = 3 - 4j
print(a + b, a - b, a * b, a / b)
print(-a, +a, abs(3 + 4j), abs(-3 - 4j), abs(0j))

# Mixed arithmetic with int, bool, float, big int
print(a + 5, 5 + a, a - 5, 5 - a, a * 5, 5 * a, a / 5, 5 / a)
print(a + True, True + a, a * False, False * a, a / True)
print(a + 2.5, 2.5 + a, a - 2.5, 2.5 - a, a * 2.5, 2.5 * a, a / 2.5, 2.5 / a)
big = 10**25
print(a + big, big + a, a - big, big - a, a * big, big * a)

# Augmented assignments
z = 1 + 2j
z += 3
z -= 1j
z *= 2
z /= 2
z **= 2
print(z)

# Smith's division & overflow-safe abs
print(complex(1e308, 1e308) / complex(1e308, 1e308))
print(complex(1e-308, 1e-308) / complex(1e-308, 1e-308))
print(complex(1e308, 1e308) / complex(1e-308, 0))
print(1j / 2j, (3 + 4j) / (1 - 2j))
print(abs(complex(1e308, 1e308)))
print(abs(complex(float("inf"), float("nan"))))
print(abs(complex(float("nan"), float("inf"))))
print(abs(complex(float("nan"), 1.0)))

# Exponentiation: ** and pow()
print(0j ** 0, 0j ** 0j, 0j ** 2, 1j ** 2, 1j ** 3, 1j ** 4)
print((1 + 2j) ** 0, (1 + 2j) ** 1, (1 + 2j) ** 2, (1 + 2j) ** -2)
print(pow(1 + 2j, 3), pow(1 + 2j, 3, None), pow(2, 1j))
print((-1 + 0j) ** 0.5, (-1 - 0.0j) ** 0.5)
print((1 + 2j) ** (3 + 4j))
print((1 + 2j) ** -1000)
print(complex(float("nan"), 0) ** 0)
print(complex(float("inf"), 0) ** 0)
print(complex(1, 0) ** complex(0, 1))

# Mixed Value container dispatch
vals = [1 + 2j, 3, 2.5, True, 3 - 4j, 10**20]
for x in vals:
    print(x + vals[0], vals[0] + x, x * vals[0], vals[0] - x)
print(vals[0] / vals[1], vals[1] / vals[0], vals[0] / vals[4])
print(vals[0] ** 2, (1 + 2j) ** vals[1], pow(vals[0], 2), pow(1 + 2j, vals[1]))

# Error cases: ZeroDivisionError, OverflowError, ValueError
for fn in [
    lambda: (1 + 2j) / 0,
    lambda: (1 + 2j) / 0j,
    lambda: 1 / 0j,
    lambda: 0j ** -1,
    lambda: 0j ** -1j,
    lambda: 0j ** 1j,
    lambda: abs(complex(1.7e308, 1.7e308)),
    lambda: (1e308 + 1e308j) ** 2,
    lambda: (1 + 2j) ** 1000,
    lambda: (2 + 0j) ** 10000,
    lambda: complex(float("inf"), 0) ** 2,
    lambda: (1 + 2j) + 10**400,
    lambda: pow(1j, 2, 3),
    lambda: pow(1, 2, 3j),
]:
    try:
        fn()
        print("NO_ERROR")
    except Exception as e:
        print(type(e).__name__, str(e))
