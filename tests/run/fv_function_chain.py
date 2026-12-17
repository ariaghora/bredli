# several names for one function and calls through any of them
def add3(x: int) -> int:
    return x + 3


a = add3
b = a
c = b
print(a(1), b(2), c(3), add3(4))
fs = [a, b, c, add3]
print([f(0) for f in fs])
total = 0
for f in fs:
    total = f(total)
print(total)
