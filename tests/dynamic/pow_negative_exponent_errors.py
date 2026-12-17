import sys

try:
    print(0 ** -1)
except ZeroDivisionError as e:
    print("zde", e)
b = -1
try:
    print(0 ** b)
except ZeroDivisionError as e:
    print("zde", e)
print(3 ** b, True ** b, False ** 2)
flag = True
print(flag ** b, 2 ** flag)
n = len(sys.argv) - 5
print(2 ** n)
print(10 ** -n)
xs = [1, 2, 3]
print(2 ** (len(xs) - 5), 2 ** len(xs))
