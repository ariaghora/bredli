# TypeError: f() got multiple values for argument 'a'
def f(a: int) -> int:
    return a


print("before")
print(f(1, a=2))
