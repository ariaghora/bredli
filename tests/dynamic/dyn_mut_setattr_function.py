class Obj:
    pass


def add(a, b):
    return a + b


def greet(name):
    return 'hi ' + name


o = Obj()
setattr(o, 'add', add)
setattr(o, 'greet', greet)
print(o.add(2, 3), o.add('a', 'b'))
print(o.greet('bob'))
name = 'g' + 'reet'
print(getattr(o, name)('amy'))
