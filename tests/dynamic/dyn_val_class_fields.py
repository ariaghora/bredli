class Cell:
    def __init__(self, v):
        self.v = v

    def show(self):
        return type(self.v).__name__ + ':' + str(self.v)


cells = [Cell(1), Cell('s'), Cell([1, 2]), Cell(None), Cell(2.5), Cell(Cell(3))]
for c in cells:
    print(c.show() if not isinstance(c.v, Cell) else 'nested ' + c.v.show())
cells[0].v = 'now str'
cells[1].v = cells[1].v + '!'
print(cells[0].show(), cells[1].show())
