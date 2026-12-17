# getattr / hasattr / bound methods of builtin values: names that a class of the program also uses
class K:
    def __init__(self) -> None:
        self.real = 3
        self.count = 4
        self.imag = 5
        self.numerator = 6
        self.denominator = 7

    def sort(self) -> int:
        return 0

    def bit_length(self) -> int:
        return 0

    def get(self) -> int:
        return 0

    def join(self) -> int:
        return 0

    def upper(self) -> int:
        return 0


vals = [K(), 5, 2.5, True, 'a-b', [3, 1, 2], {'k': 1}, (1, 2, 1), None]
for v in vals[:4]:
    print(v.real, getattr(v, 'real', 9), hasattr(v, 'real'))
print(getattr(vals[1], 'imag', 9), getattr(vals[2], 'imag', 9), getattr(vals[3], 'numerator', 9), getattr(vals[1], 'denominator', 9))
print(hasattr(vals[1], 'real'), hasattr(vals[4], 'real'), hasattr(vals[5], 'real'), hasattr(vals[8], 'real'))
print(hasattr(vals[1], 'bit_length'), hasattr(vals[2], 'bit_length'), hasattr(vals[4], 'join'), hasattr(vals[5], 'join'), hasattr(vals[5], 'sort'), hasattr(vals[6], 'get'), hasattr(vals[7], 'count'))
for v in vals[1:]:
    print(hasattr(v, 'count'), getattr(v, 'count', 'none') == 'none')
m = vals[5].sort
m()
print(vals[5], vals[1].bit_length(), getattr(vals[1], 'bit_length')(), getattr(vals[4], 'join')(['x', 'y']), getattr(vals[6], 'get')('k'), getattr(vals[6], 'get')('q', 7))
up = vals[4].upper
print(up(), vals[1].real, vals[1].numerator, vals[2].real, vals[3].real, vals[3].imag)
name = 'co' + 'unt'
print(hasattr(vals[5], name), getattr(vals[5], name)(1), getattr(vals[7], name)(1), getattr(vals[4], name)('-'), getattr(vals[1], name, 'no'))
names = ['sort', 'get', 'upper', 'bit_length', 'zfill', 'nothing_here']
for v in vals[1:]:
    print([hasattr(v, n) for n in names])
dunders = ['__len__', '__add__', '__class__', '__doc__', '__bool__', '__iter__', '__getitem__', '__hash__', '__nope__', '__index__', '__contains__']
for v in vals[1:]:
    print([hasattr(v, n) for n in dunders])
print(hasattr(vals[0], 'real'), hasattr(vals[0], 'sort'), hasattr(vals[0], 'zzz'))
