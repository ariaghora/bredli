# TypeError: u() missing 1 required keyword-only argument: 'b' (called through a function value, which cannot pass keywords)
def u(a, *, b):
    return a


f = u
print("before")
print(f(1))
