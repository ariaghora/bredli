# Star unpacking on min/max and variadic math functions
import math

xs = [3, 1, 4, 1, 5, 9, 2]
print("min_star:", min(*xs))
print("max_star:", max(*xs))

words = ["pear", "fig", "apple", "kiwi"]
print("min_star_key:", min(*words, key=lambda w: len(w)))
print("max_star_key:", max(*words, key=lambda w: len(w)))

empty = []
print("min_default:", min(empty, default=-1))
print("max_default:", max(empty, default=99))

nums = [24, 36, 60]
print("gcd_star:", math.gcd(*nums))
print("lcm_star:", math.lcm(*nums))
print("hypot_star:", round(math.hypot(*[3.0, 4.0, 12.0]), 6))
print("gcd_0:", math.gcd(*[]))
print("lcm_0:", math.lcm(*[]))
