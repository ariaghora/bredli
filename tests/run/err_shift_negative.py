# a negative shift count raises ValueError (exit 1) after earlier output
def shl(a: int, n: int) -> int:
    return a << n


print(shl(1, 0))
print(shl(5, 3))
print(shl(-1, 63))
print('before')
print(shl(1, -1))
print('not reached')
