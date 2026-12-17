# TypeError: set.add() takes exactly one argument (2 given)
s = {1}
s.add(1)
s.add(2, 3)
print('unreachable')
