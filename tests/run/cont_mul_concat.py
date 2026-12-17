# list, tuple and str concatenation and repetition; repeating a nested list repeats the same inner list
a: list[int] = [1, 2]
b: list[int] = [3]
c = a + b
print(c, a, b, a * 3, 2 * b, a * 0, a * -1, [0] * 5)
c.append(9)
print(c, a)
row: list[int] = [0, 0]
grid: list[list[int]] = [row] * 3
grid[0][0] = 7
print(grid, row)
grid2: list[list[int]] = [[0, 0] for _ in range(3)]
grid2[0][0] = 7
print(grid2)
print((1, 2) + (3,), (1,) * 3, () + (1,), (1, 2) * 0)
print("ab" * 3, 3 * "ab", "ab" * 0, "ab" * -2, "x" + "y" * 2)
s = "abc"
s += "def"
s *= 2
print(s)
print(len([0] * 1000), len("ab" * 1000), len(a + a + a))
