# list, dict and tuple arguments to unannotated parameters
def size(x):
    return len(x)


def has(x, item):
    return item in x


def biggest(x):
    return max(x)


def total(x):
    t = 0
    for e in x:
        t += e
    return t


print(size([1, 2, 3]), size({1: 2}), size((1, 2)), size("hello"))
print(has([1, 2], 2), has({"a": 1}, "b"), has((1, 2), 3), has("abc", "bc"))
print(biggest([3, 9, 2]), biggest((1.5, 0.5)), biggest("hello"))
print(total([1, 2, 3]), total((1.5, 2.5)), total({1: 0, 2: 0}), total([True, True]))
