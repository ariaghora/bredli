# TypeError: object of type 'Thing' has no len()
class Thing:
    pass


items = [Thing(), [1, 2]]
print(len(items[1]))
print(len(items[0]))
