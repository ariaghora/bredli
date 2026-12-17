# expect-error: depends on CPython's object caching
class Box:
    pass


items = [Box(), Box()]
items.append(1000)
print(items[0] is items[1])
