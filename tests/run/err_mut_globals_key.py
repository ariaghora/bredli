# item 7 (run-time changes of classes and names): globals key (error exit)
known = 1
print(globals()['known'])
key = 'no' + 'pe'
print(globals()[key])
print('unreachable')
