# AttributeError of a list held in a Value: the suggestion comes from dir(list)
def grab(xs):
    return getattr(xs, "append" + "d")


print(grab([1, 2]))
print("unreachable")
