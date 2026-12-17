# math.lgamma: CPython's own Lanczos implementation, so the digits are python3's, with its errors.
import math

xs = [0.5, 1, 1.5, 2, 2.5, 3, 4.75, 10, 100, 1e-30, -0.5, -1.5, -2.5, -100.5, 171.62, 1e10, 1e300, math.inf, -math.inf, math.nan, 3e-21, 1e-20, 5.0, 4.999999]
for x in xs:
    print(x, math.lgamma(x))
for bad in [0, 0.0, -1, -2.0, -100]:
    try:
        print(math.lgamma(bad))
    except ValueError as e:
        print("ValueError", e)
try:
    print(math.lgamma(1e308 * 10))
except OverflowError as e:
    print("OverflowError", e)
print(math.lgamma(True), math.lgamma(7))
