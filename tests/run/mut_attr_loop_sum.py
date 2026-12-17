# item 7 (run-time changes of classes and names): attr loop sum
class Acc:
    pass


acc = Acc()
for i in range(5):
    setattr(acc, 'k' + str(i), i * i)
total = 0
for i in range(5):
    total += getattr(acc, 'k' + str(i))
print(total)
for i in range(5):
    delattr(acc, 'k' + str(i))
print([hasattr(acc, 'k' + str(i)) for i in range(5)])
