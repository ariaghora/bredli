# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
class Box:
    def __init__(self, v: int) -> None:
        self.v = v


boxes = [Box(4611686018427387904), Box(4611686018427387904)]
total = 0
for b in boxes:
    total += b.v
    print(total)
