# int() / float() of ASCII string literals (the only str form canopy accepts), compared with python3
print(int("12"), int(" 12 "), int("-7"), int("+7"), int("1_000"), int("\t\n 5 \r"), int("1" "2"), int("\x31"))
print(float("1.5"), float(" 1e3 "), float("-inf"), float("nan"), float("1_0.5"), float(".5"), float("5."))
print(float("1e400"), float("-1e400"), float("1e-400"), float("Infinity"), float("-NaN"), float("0"))
print(int("007"), int("-0"), float("1E5"), float("+.5e-2"))
