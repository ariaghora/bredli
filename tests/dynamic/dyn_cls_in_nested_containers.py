# instances inside dicts of lists, lists of lists, and returned from comprehensions
class P:
    def __init__(self, n):
        self.n = n

    def sq(self):
        return self.n * self.n


groups = {"odd": [P(1), P(3)], "even": [P(2), P(4), P(6)]}
for k in groups:
    print(k, [p.sq() for p in groups[k]])
print(sum(p.n for p in groups["even"]))
grid = [[P(r * 3 + c) for c in range(3)] for r in range(2)]
print([[p.n for p in row] for row in grid])
grid[1][2].n = 100
print(grid[1][2].sq(), grid[0][0].sq())
