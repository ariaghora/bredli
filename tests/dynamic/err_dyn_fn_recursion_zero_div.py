# ZeroDivisionError at the bottom of a recursion
def ratio(n):
    if n < 0:
        return 1 // n
    if n == 0:
        return 1 // n
    return ratio(n - 1)


print(ratio(-3))
print(ratio(4))
print("unreachable")
