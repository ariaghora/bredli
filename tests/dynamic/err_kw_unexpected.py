# TypeError: f() got an unexpected keyword argument 'z'
def f(a: int) -> int:
    return a


print("before")
print(f(a=1, z=2))
