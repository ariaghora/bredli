# augmented assignment on str: += and *=, with variables and expressions
s: str = 'ab'
s += 'cd'
print(s)
s += s
print(s, len(s))
s *= 2
print(s, len(s))
s *= 0
print('[' + s + ']', len(s))
s += 'x'
s *= 1
print(s)
s *= -3
print('[' + s + ']')
t: str = 'z'
n: int = 3
t *= n
print(t)
t += str(n) + str(n)
print(t)
n *= 2
t *= n - 4
print(t)
u: str = ''
u += ''
print(len(u))
for i in range(4):
    u *= 2
    u += str(i)
    print(u)
