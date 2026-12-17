# 0 >> negative still raises ValueError (exit 1): the count is checked first
def shr(a: int, n: int) -> int:
    return a >> n


print(shr(0, 5))
print('before')
print(shr(0, -3))
print('not reached')
