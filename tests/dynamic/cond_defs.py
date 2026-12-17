# def inside module-level if / try / except / else / for / while
FLAG = True
if FLAG:
    def f(x, y=2):
        return x + y
else:
    def f(x, y=3):
        return x * y
print(f(1), f(1, 5), f.__name__)

if not FLAG:
    def f(x, y=2):
        return -1
print(f(10))

try:
    from posix import nonexistent as pick
except ImportError:
    def pick(p):
        return p + 1
else:
    def pick2(p):
        return p
print(pick(1))

i = 0
for i in range(3):
    def g(n):
        return n * i
    print(g(10))
print(g(10))

k = 0
while k < 2:
    def h(n, acc=[]):
        acc.append(n)
        return len(acc)
    print(h(1), h(2))
    k += 1

if FLAG:
    def fact(n):
        return 1 if n <= 1 else n * fact(n - 1)
    print(fact(6))


def deco(fn):
    def wrapper(*a):
        return fn(*a) * 10
    return wrapper


if FLAG:
    @deco
    def decorated(n):
        return n + 1
    print(decorated(1))

if not FLAG:
    def never():
        return 1
try:
    never()
except NameError:
    print('NameError')
