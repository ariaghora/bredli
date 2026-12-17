# globals() is a plain dict: keys that are not str are stored too
keys = [1, None, 2.5, (1, 2), 'name_a', True, -7, (3, 'x')]
vals = [10, 20, 30, 40, 50, 60, 70, 80]
for i in range(len(keys)):
    globals()[keys[i]] = vals[i]
print(globals()[keys[0]], globals()[keys[1]], globals()[keys[2]], globals()[keys[3]])
print(globals()['name_a'])
print(globals()[keys[4]])
print(globals()[keys[5]], globals()[keys[6]], globals()[keys[7]])
other = [1.0, 2, (1, 2), (3, 'x'), None]
for k in other:
    if k != 2:
        print(globals()[k])
globals()[keys[0]] = 'replaced'
print(globals()[other[0]])
print(len(keys), keys[0])
