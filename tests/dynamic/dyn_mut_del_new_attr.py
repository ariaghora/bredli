class Obj:
    pass


o = Obj()
o.a = 1
print(hasattr(o, 'a'))
del o.a
print(hasattr(o, 'a'))
o.a = 'back'
print(o.a)
setattr(o, 'b', 2)
delattr(o, 'b')
print(hasattr(o, 'b'), hasattr(o, 'a'))
