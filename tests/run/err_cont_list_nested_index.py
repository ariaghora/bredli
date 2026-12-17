# IndexError on the second index of grid[i][j]; the first index and earlier prints succeed
grid: list[list[int]] = [[1, 2], [3, 4]]
print(grid[1][1], grid[-1][-2])
j = 2
for i in range(2):
    print(i)
    print(grid[i][j])
