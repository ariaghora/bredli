# &= |= ^= >>= <<= on ints and bools
x: int = 0b1111_0000
x &= 0b1010_1010
print(x)
x |= 0b0000_0101
print(x)
x ^= 0xFF
print(x)
x >>= 2
print(x)
x <<= 3
print(x)
n: int = -100
n >>= 3
print(n)
n &= 0x7F
print(n)
n |= -256
print(n)
n ^= -1
print(n)
m: int = 9223372036854775807
m ^= -1
print(m)
m >>= 63
print(m)
m |= 9223372036854775807
print(m)
m &= -9223372036854775807 - 1
print(m)


def ops(v: int, k: int) -> int:
    v &= k
    v |= 1
    v ^= k >> 1
    v >>= 1
    return v


print(ops(255, 15), ops(-1, 6), ops(0, 0), ops(1000, 1000))
acc: int = 0
for i in range(1, 20):
    acc ^= i << i % 5
    acc |= i & 1
print(acc)
b: bool = True
b &= False
print(b)
b |= True
print(b)
b ^= True
print(b)
b ^= True
print(b)
k: int = 5
k &= True
print(k)
k |= True
k ^= 6
k >>= True
print(k)
