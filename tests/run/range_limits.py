# ranges near the 64-bit limits: the counter must not overflow past the end
for i in range(9223372036854775805, 9223372036854775807):
    print(i)
for i in range(9223372036854775800, 9223372036854775807, 4):
    print(i)
for i in range(9223372036854775806, 9223372036854775807):
    print(i)
for i in range(-9223372036854775806, -9223372036854775807 - 1, -1):
    print(i)
for i in range(-9223372036854775800, -9223372036854775807 - 1, -3):
    print(i)
for i in range(-9223372036854775807 - 1, -9223372036854775807 + 2):
    print(i)
for i in range(9223372036854775806, 9223372036854775807 - 4, -2):
    print(i)
big: int = 9223372036854775807
count: int = 0
for i in range(big - 3, big):
    count += 1
print(count, i)
for i in range(big - 1, big, 1000000):
    print(i)
print('done')
