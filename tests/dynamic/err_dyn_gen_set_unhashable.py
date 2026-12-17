# set() of a generator expression adds each item as it is produced: the unhashable first item raises before the second is made
def mk(x):
    print("make", x)
    return [x]


print(len(set(x for x in range(2))))
print(set(mk(x) for x in range(3)))
