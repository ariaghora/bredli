# KeyError: 'pop from an empty set'
s: set[int] = {1}
s.pop()
print(len(s))
s.pop()
print('unreachable')
