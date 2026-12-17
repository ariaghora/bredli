class Box:
    def __init__(self, v):
        self.v = v

    def show(self):
        return 'class show ' + str(self.v)


a = Box(1)
b = Box(2)
print(a.show(), b.show())
a.show = lambda: 'a.show called, v=' + str(a.v)
print(a.show(), b.show())


def patched(self):
    return 'patched ' + str(self.v)


Box.show = patched
print(a.show(), b.show())
print(Box(3).show())
