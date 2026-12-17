# comparisons of bool-holding int and float slots with bools, ints and floats
i: int = True
j: int = False
f: float = True
g: float = False
print(True == 1, True == 1.0, False == 0, False == 0.0, True != 1)
print(i == 1, i == 1.0, j == 0, j == 0.0, i == True, i == j, i != j, i != 1, i == 2)
print(i < 2, i > 0, i <= 1, i >= 1, i < 1, i > 1, j < 1, j >= 0)
print(i < 1.5, i > 0.5, i <= 1.0, i >= 1.0, i < 1.0, i > 1.0, j < 0.5, j == -0.0)
print(f == 1, f == 1.0, f == True, g == 0, g == False, f != g)
print(f < 2, f > 0, f <= 1, f >= 1.0, f < 1.5, g < 0.5, g > -0.5)
print(i < f, i == f, i <= f, j == g, j < f, f > g, i > j)
print(False < True, True > False, True >= True, False <= False, True <= False)
print(0 < i <= 1, 0 < i < 1, 0.5 < f < 1.5, -1 < j < 1, j < i < 2)
print(i == 1 == f, 2 > i > j, 1 == i == True)
print(i < 9223372036854775807, j > -9223372036854775807 - 1, i == 9007199254740993, f == 9007199254740993)
print(i == 9007199254740992.0, i < 9007199254740993.0, j > -9007199254740993.0)
