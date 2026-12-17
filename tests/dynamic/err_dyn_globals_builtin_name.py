# builtins are not module globals: globals()['print'] is a KeyError
ks = ['print']
print('start')
print(globals()[ks[0]])
