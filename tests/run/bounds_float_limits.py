# Float extremes: largest/smallest doubles and int/float conversion at the limits
big: float = 1.7976931348623157e308
tiny: float = 5e-324
print(big, -big, tiny, -tiny, big / 2, tiny * 2, tiny / 2)
print(big > 1e308, tiny > 0.0, tiny / 2 == 0.0, big - 1.0 == big)
print(2.2250738585072014e-308, 2.225073858507201e-308, 1e-310)
print(int(9.223372036854775e18), int(-9.223372036854775e18), int(4.611686018427388e18))
print(float(9223372036854775807) == 9223372036854775808.0, float(9223372036854775807))
print(9223372036854775807 + 0.0, 9223372036854775807 * 1.0 == 2.0 ** 63)
print(9007199254740993 + 0.0, 9007199254740993 - 0.0, 9007199254740993.0)
print(1e308 + 1e308 == float('inf'), -1e308 - 1e308 == float('-inf'))
print(big * 0.5, big // 1e300, big % 1e300 > 0.0)
