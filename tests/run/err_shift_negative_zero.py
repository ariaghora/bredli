# a negative shift count raises ValueError even when the left operand is 0
def shl(a: int, n: int) -> int:
    return a << n


print(shl(0, 5))
print(shl(0, 100))
print('before')
print(shl(0, -1))
print('not reached')
