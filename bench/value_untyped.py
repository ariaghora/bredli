# mixed-type (tagged value) code: unannotated functions fed ints, floats and strs, and a mixed list
def mix(a, b):
    return a * 2 + b


def total(xs):
    s = 0
    for x in xs:
        s = s + x
    return s


items = [1, 2.5, 3, 4.25, 5]
acc = 0
for i in range(6000000):
    acc = acc + mix(i % 10, items[i % 5])
    if i % 2000000 == 0:
        print(acc)
print(acc)
big = 0
for r in range(1200000):
    big = big + total(items)
print(big)
w = ''
for i in range(5000):
    w = mix(w, 'x') if i % 1000 == 999 else w
print(len(w))
