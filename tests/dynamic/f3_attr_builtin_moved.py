# setattr / hasattr on builtin values that compiled to an error before
# (moved here from tests/reject: mut_setattr_list, mut_setattr_str, setattr_call, val_hasattr_real_of_int)
items = [1, 2, 3]
name = 'ex' + 'tra'
try:
    setattr(items, name, 1)
except AttributeError as e:
    print(e)
print(len(items))
label = 'abc'
print(hasattr(label, 'x'))
try:
    setattr(label, 'x', 1)
except AttributeError as e:
    print(e)
x = 1
try:
    setattr(x, "real", 2)
except AttributeError as e:
    print(e)
x = 5
x = "s"
print(hasattr(5, "real"))
