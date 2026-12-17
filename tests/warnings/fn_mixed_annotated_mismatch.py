# A mixed function called with a str for its annotated parameter.
# warning: 7: parameter 'a' of f is int (line 3), but str is passed here [-Wannotation]
def f(a: int, b):
    return a + b


print(f("x", 1))
