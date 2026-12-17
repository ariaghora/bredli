# item 7 (run-time changes of classes and names): globals read used
alpha = 1
beta = 'two'
gamma = [1, 2, 3]
print(alpha, beta, gamma)
print(globals()['alpha'])
for name in ['alpha', 'beta', 'gamma']:
    print(name, globals()[name])
key = 'be' + 'ta'
print(globals()[key] + '!')
