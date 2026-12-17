# item 7 (run-time changes of classes and names): setattr computed
class Bag:
    pass


b = Bag()
for i in range(3):
    setattr(b, 'field_' + str(i), i * 10)
for i in range(3):
    print(i, getattr(b, 'field_' + str(i)))
name = 'fi' + 'eld_2'
print(getattr(b, name))
setattr(b, name, 'now a string')
print(getattr(b, name))
names = ['alpha', 'beta']
for n in names:
    setattr(b, n, len(n))
print(getattr(b, 'alpha'), getattr(b, 'beta'))
print(hasattr(b, 'gamma'), hasattr(b, 'alpha'))
