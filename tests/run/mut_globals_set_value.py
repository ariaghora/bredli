# item 7 (run-time changes of classes and names): globals set value
total = 0


def read() -> int:
    return total


print(read())
globals()['total'] = 5
print(read(), total)
for i in range(3):
    globals()['total'] = i * 10
    print(read())
key = 'to' + 'tal'
globals()[key] = 99
print(total)
