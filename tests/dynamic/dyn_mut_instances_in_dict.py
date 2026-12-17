class Cell:
    def __init__(self, v):
        self.v = v


cells = {}
for k in ['a', 'b', 'c']:
    cells[k] = Cell(len(k))
for k in cells:
    setattr(cells[k], 'name_' + k, k.upper())
for k in cells:
    c = cells[k]
    print(k, c.v, getattr(c, 'name_' + k), hasattr(c, 'name_a'))
