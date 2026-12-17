# codon_gap: setattr/getattr with a computed attribute name
class Bag:
    pass


b = Bag()
for i in range(3):
    setattr(b, 'field_' + str(i), i * 10)
for i in range(3):
    print(i, getattr(b, 'field_' + str(i)))
name = 'fi' + 'eld_2'
print(getattr(b, name))
setattr(b, name, 'now a string')
print(getattr(b, name))


class Rec:
    def __init__(self):
        self.alpha = 1
        self.beta = 'two'


r = Rec()
for n in ['alpha', 'beta', 'gamma']:
    print(n, hasattr(r, n), getattr(r, n, 'missing'))
