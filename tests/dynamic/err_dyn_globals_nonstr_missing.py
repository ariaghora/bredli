# a missing non-str key is a KeyError, like any dict
keys = [1, 2]
globals()[keys[0]] = 'one'
print(globals()[keys[0]])
print(globals()[keys[1]])
