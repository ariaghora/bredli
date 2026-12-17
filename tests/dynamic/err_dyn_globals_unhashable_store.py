# an unhashable key is a TypeError, like any dict
keys = [1, [2]]
globals()[keys[0]] = 'one'
print(globals()[keys[0]])
globals()[keys[1]] = 'two'
print('unreachable')
