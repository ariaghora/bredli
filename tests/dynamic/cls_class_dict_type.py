class Base:
    pass


K = type('K', (), {'z': 1})
K2 = type('K2', (Base,), {'z': 1, 'm': lambda self: 1})
E = type('E', (Exception,), {})
M = type('M', (type,), {})
S = type('S', (), {'__slots__': ('a', 'b')})
S2 = type('S2', (), {'__slots__': ()})
SD = type('SD', (), {'__slots__': ('a', '__dict__')})
for c in (K, K2, E, M, S, S2, SD):
    print(c.__name__, list(c.__dict__))
print(K.__dict__)
print(S.__dict__['a'], S.__dict__['__slots__'], type(S.a).__name__)
try:
    K.__dict__['q'] = 1
except TypeError as e:
    print(e)
try:
    del K.__dict__['z']
except TypeError as e:
    print(e)
d = K.__dict__
K.added = 5
print('added' in d, list(d)[-1], d['added'])
del K.added
print('added' in d)
print(type(d).__name__, d['z'], len(d), 'z' in d, d.get('nope', 'dflt'), list(d.items())[0], d.copy()['z'])
s = S()
try:
    s.a
except AttributeError as e:
    print(e)
s.a = 1
print(s.a, s.__dict__ if False else 'ok')
print(K.__module__, K.__qualname__)
setattr(K, '__na' + 'me__', 'Renamed')
setattr(K, '__qual' + 'name__', 'Outer.Renamed')
print(K.__name__, K.__qualname__, K)
print(K2.__dict__['m'] is not None, K2().m())
