# bool and None arguments to unannotated parameters
def show(x):
    return str(x) + "/" + type(x).__name__


def is_empty(x):
    return x is None


def flip(x):
    return not x


print(show(True), show(False), show(None))
print(is_empty(None), is_empty(0), is_empty(""), is_empty([]))
print(flip(True), flip(0), flip(""), flip(None), flip([1]), flip(2.5), flip({}))
