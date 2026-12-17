# a class is a module-level name: globals()['K'] reads it once the class statement ran
class K:
    def __init__(self) -> None:
        self.v = 3

class Empty:
    pass

print(globals()['K'])
k = globals()['K']()
print(k.v)
names = ['K', 'Empty']
for n in names:
    c = globals()[n]
    print(c, n)
e = globals()[names[1]]()
print(hasattr(e, 'zz'))
