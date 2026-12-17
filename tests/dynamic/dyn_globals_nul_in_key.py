# a key with a NUL character is a different name from its prefix
a = 1
ks = ['a', 'a\x00b']
globals()[ks[1]] = 7
print(globals()[ks[0]], globals()[ks[1]])
globals()[ks[0]] = 3
print(a)
