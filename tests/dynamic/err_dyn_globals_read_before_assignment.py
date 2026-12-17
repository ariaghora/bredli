# a module variable read through globals() before its first assignment is a KeyError
ks = ['x']
print('start')
print(globals()[ks[0]])
x = 1
