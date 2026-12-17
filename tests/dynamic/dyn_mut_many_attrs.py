class Bag:
    pass


b = Bag()
for i in range(60):
    setattr(b, 'f' + str(i), i)
total = 0
for i in range(60):
    total += getattr(b, 'f' + str(i))
print(total)
for i in range(0, 60, 2):
    delattr(b, 'f' + str(i))
count = 0
for i in range(60):
    if hasattr(b, 'f' + str(i)):
        count += 1
print(count, hasattr(b, 'f1'), hasattr(b, 'f2'))
