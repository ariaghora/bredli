# expect-error: depends on CPython's object caching
# the same object read twice is True in CPython, but the function cannot know its arguments are one object
def same(a, b):
    return a is b


x = [1, "a"]
print(same(x[0], x[0]))
