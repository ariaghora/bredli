# KeyError: 'zz'
s: set[str] = set()
s.add('a')
print(s)
s.remove('zz')
print('unreachable')
