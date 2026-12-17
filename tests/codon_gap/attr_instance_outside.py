# codon_gap: add attributes to an instance from outside the class (not set in __init__)
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


p = Point(1, 2)
q = Point(3, 4)
p.label = 'origin-ish'
p.z = 99
print(p.x, p.y, p.z, p.label)
print(hasattr(q, 'z'), hasattr(q, 'label'))
