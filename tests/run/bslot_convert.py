# str, int, float, bool and abs applied to int and float slots that hold a bool
i: int = True
j: int = False
f: float = True
g: float = False
print(str(i), str(j), str(f), str(g))
print(len(str(i)), len(str(j)), str(i) + '!', str(g) * 2)
print(int(i), int(j), int(f), int(g))
print(float(i), float(j), float(f), float(g))
print(bool(i), bool(j), bool(f), bool(g))
print(abs(i), abs(j), abs(f), abs(g))
print(str(i) == 'True', str(1) == str(i))
k: int = int(i)
m: float = float(i)
b: bool = bool(j)
print(k, m, b)
print(int(i) + 1, float(j) + 1, abs(-i), abs(i) + abs(j))
print(str(abs(i)), str(int(g)), str(float(f)))
print(bool(i + j), bool(i - i), bool(-i))
