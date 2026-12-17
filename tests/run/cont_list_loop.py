# for loops over lists: sums, nested lists, a matrix, appending during iteration (the list is live), slices
nums: list[int] = [3, 1, 4, 1, 5, 9, 2, 6]
total = 0
biggest = nums[0]
for n in nums:
    total += n
    if n > biggest:
        biggest = n
print(total, biggest)
grid: list[list[int]] = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
for row in grid:
    line = 0
    for cell in row:
        line = line * 10 + cell
    print(line)
diag = 0
for i in range(3):
    diag += grid[i][i]
print(diag, grid[2][0], grid[-1][-1])
grid[1][1] = 50
print(grid)
queue: list[int] = [1]
count = 0
for q in queue:
    count += 1
    if q < 20:
        queue.append(q * 2)
        queue.append(q * 2 + 1)
print(count, len(queue), queue[:6])
names: list[str] = ["ann", "bob", "cy"]
for nm in names:
    print(nm, len(nm), nm.upper())
for nm in names[::-1]:
    print(nm)
