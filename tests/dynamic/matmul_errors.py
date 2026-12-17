class A:
    pass


items = [3, 'a', None, [1], A(), 2.5, 4]
try:
    print(items[0] @ items[6])
except TypeError as e:
    print(e)
try:
    print(items[3] @ items[3])
except TypeError as e:
    print(e)
try:
    print(items[4] @ items[4])
except TypeError as e:
    print(e)
try:
    print(items[1] @ items[5])
except TypeError as e:
    print(e)
for i in range(len(items)):
    try:
        items[i] @= items[6]
    except TypeError as e:
        print(i, e)
print(len(items))
v = items[0]
try:
    v @= v
except TypeError as e:
    print(e)
