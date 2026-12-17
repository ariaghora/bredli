class Thing:
    def __init__(self):
        self.k = 1


def helper():
    return 1


def info(x):
    return type(x).__name__ + ' ' + str(len(str(x)) > 0) + ' ' + str(bool(x))


for v in [0, 2.5, True, 'str', None, [1], {'a': 1}, (1, 2), Thing()]:
    print(info(v))
print(info(helper)[:8])
