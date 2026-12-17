class W:
    def __init__(self):
        self.data = [3, 1, 2]
        self.s = 'a b  c'
        self.d = {}
        self.st = {1}

    def sort(self, /, *args, **kwds):
        self.data.sort(*args, **kwds)

    def split(self, /, *args, **kwds):
        return self.s.split(*args, **kwds)

    def upd(self, /, *args, **kwds):
        self.d.update(*args, **kwds)

    def fmt(self, /, *args, **kwds):
        return '{} {x}'.format(*args, **kwds)

    def sadd(self, /, *args):
        self.st.update(*args)

    def lines(self, /, *args, **kwds):
        return 'a\nb\n'.splitlines(*args, **kwds)

    def tabs(self, /, *args, **kwds):
        return 'a\tb'.expandtabs(*args, **kwds)


w = W()
w.sort(reverse=True)
print(w.data)
w.sort(key=lambda v: -v)
print(w.data)
w.sort(key=None, reverse=False)
print(w.data)
print(w.split(), w.split(maxsplit=1), w.split(' '), w.split(sep=' '), w.split(' ', 2), w.split(*[' '], **{'maxsplit': 1}))
w.upd(a=1)
w.upd({'b': 2}, c=3)
w.upd([('d', 4)])
print(w.d)
print(w.fmt(1, x=2))
w.sadd([5, 6])
print(w.st)
print(w.lines(keepends=True), w.lines(), w.tabs(tabsize=4), w.tabs(2), w.tabs())
for args, kw in (((1,), {}), ((), {'foo': 1}), ((' ',), {'sep': ' '}), ((1, 2), {'key': None}), ((), {'key': 1})):
    for m in (w.sort, w.split, w.upd, w.lines):
        try:
            print(m(*args, **kw))
        except TypeError as e:
            print(m.__name__, e)
