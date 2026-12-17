# expect-error: not defined
def make_global():
    global made
    made = 42


make_global()
print(made)
