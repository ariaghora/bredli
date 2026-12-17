# codon_gap: delete an instance attribute at runtime
class Item:
    def __init__(self):
        self.a = 1
        self.b = 2


it = Item()
print(hasattr(it, 'b'))
del it.b
print(hasattr(it, 'b'))
print(it.a)
