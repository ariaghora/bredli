# the module attributes of a script that globals() holds
names = ['__name__', '__package__', '__spec__']
for n in names:
    print(n, globals()[n])
print(globals()['__name__'] == __name__)
print(globals()['__name__'] + '!')
