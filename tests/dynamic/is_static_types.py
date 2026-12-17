# `a is b` between operands whose static types differ is False whatever CPython caches; the same variable on both sides is True
class Box:
    pass


a = 1
s = "x"
f = 1.5
t = (1, 2)
lst = [1]
d = {1: 2}
flag = True
box = Box()
print(a is s, a is f, a is flag, s is lst, lst is d, t is a, f is s, box is a, lst is box, s is box)
print(a is not s, a is not f, a is not flag, box is not a, lst is not box)
print(a is a, s is s, f is f, t is t, lst is lst, d is d, flag is flag, box is box)
print(a is not a, s is not s, t is not t, lst is not lst, box is not box)
nan = float("nan")
print(nan is nan, nan is not nan)
