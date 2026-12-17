class Obj:
    pass


o = Obj()
setattr(o, 'ab', 1)
print(getattr(o, 'a' + 'b'))
print(getattr(o, 'a' + 'c', 'dflt'))
print(getattr(o, 'a' + 'c'))
