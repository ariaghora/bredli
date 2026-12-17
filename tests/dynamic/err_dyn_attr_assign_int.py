# was tests/reject/attribute_assign.py (`x = 1; x.foo = 2`, a compile error); an attribute store on a builtin value now compiles and raises CPython's AttributeError
x = 1
try:
    x.foo = 2
except AttributeError as e:
    print(type(e).__name__, e)
print("before")
x.foo = 2
print("not reached")
