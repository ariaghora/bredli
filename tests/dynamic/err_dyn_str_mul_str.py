# TypeError: can't multiply sequence by non-int of type 'str'
xs = ["ab", 3, "c"]
print(xs[0] * xs[1], xs[1] * xs[0])
print(xs[0] * xs[2])
