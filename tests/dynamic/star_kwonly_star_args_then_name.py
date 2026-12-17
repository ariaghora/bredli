def f(*args, b):
    return (args, b)


print(f(b=1))
print(f(1, 2, b=3))
print(f(*[1, 2], b=4))
print(f(*[5], **{"b": 6}))
try:
    f(1)
except TypeError as e:
    print(e)
try:
    f(1, b=2, c=3)
except TypeError as e:
    print(e)
