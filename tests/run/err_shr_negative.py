# a negative >> shift count raises ValueError (exit 1) after earlier output
def shr(a: int, n: int) -> int:
    return a >> n


print(shr(8, 0))
print(shr(-8, 2))
print(shr(5, 70))
print('before')
print(shr(1, -1))
print('not reached')
