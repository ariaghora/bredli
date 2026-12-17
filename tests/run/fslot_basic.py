# an int stored in a float slot stays an int: print, str, int, abs, unary minus
f: float = 1
print(f)
print(str(f))
print(int(f))
print(abs(f))
print(-f)
print(+f)
g: float = -7
print(g, abs(g), -g)
h: float = 0
print(h, -h)
z: float = 1.0
print(z)
big: float = 9223372036854775807
print(big)
print(big - 1)
nb: float = -9223372036854775807 - 1
print(nb)
print(bool(f), bool(h), bool(z))
print(float(f), float(g))
print('v=' + str(f) + ' w=' + str(z))
print(f, z, sep=' | ', end='!\n')
