xs = [10, 'b', [1, 2], (3, 4), {'k': 'v'}, 'hello']
print(xs[0], xs[-1], xs[2][1], xs[3][0], xs[4]['k'], xs[5][1], xs[5][-1])
xs[2][0] = 'changed'
xs[4]['new'] = 5
print(xs)
t = xs[3]
print(t[-1], t[0:1], xs[5][1:3], xs[2][::-1])
d = {'a': [1, 2, 3]}
d['a'][1] = 20
del d['a'][0]
print(d)
