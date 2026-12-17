# Nested containers: contradicting an inner element warns against the outer declaration and widens reads.
# warning: 7: grid is declared list[list[int]] at line 5, but str is appended here [-Wannotation]
# warning: 10: dd is declared dict[str, list[int]] at line 9, but str is appended here [-Wannotation]
# warning: 17: grid is declared list[list[int]] at line 5, but str is appended here [-Wannotation]
grid: list[list[int]] = [[1]]
print(grid)
grid[0].append("z")
print(grid)
dd: dict[str, list[int]] = {"a": [1]}
dd["a"].append("w")
print(dd)
y: int = grid[0][0]
print(y)
z: int = dd["a"][1]
print(z)
row = grid[0]
row.append("q")
print(grid)
w: int = grid[0][2]
print(w)
