# float ** huge bracketed literal exponent that does not overflow: result 0.0 or 1.0
big: float = 2.0
small: float = 0.5
minus_one: float = -1.0
one: float = 1.0
print(big ** -((1e300)))
print(small ** ((1e300)))
print(big ** -(1e300), small ** (1e300))
print(minus_one ** -((1e300)), minus_one ** ((1e300)), minus_one ** (-(1e300)))
print(one ** -((1e300)), one ** ((1e300)))
print(-big ** 2.0, (-big) ** -(2.0), (-big) ** ((-1)))
