# functions that sometimes return a value and sometimes fall off the end (None)
def find(xs, target):
    for i in range(len(xs)):
        if xs[i] == target:
            return i


def note(x):
    if x > 0:
        print("positive", x)


print(find([5, 6, 7], 6), find([5, 6, 7], 9), find("abc", "c"))
print(note(3))
print(note(-3))
r = note(1.5)
print(r is None, type(r).__name__)
