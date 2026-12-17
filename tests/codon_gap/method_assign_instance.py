# codon_gap: assign a function to one instance only (other instances are unaffected)
class Box:
    def __init__(self, v):
        self.v = v


a = Box(1)
b = Box(2)
a.show = lambda: 'a.show called, v=' + str(a.v)
print(a.show())
print(hasattr(a, 'show'), hasattr(b, 'show'))
