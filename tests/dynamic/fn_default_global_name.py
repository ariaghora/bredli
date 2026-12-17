limit = 10


def clip(x, hi=limit):
    return x if x < hi else hi


print(clip(3))
