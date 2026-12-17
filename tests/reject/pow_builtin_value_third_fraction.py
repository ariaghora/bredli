# expect-error: ** with a float operand needs
# the third argument is a Value that is None at run time
zs = [None]
print(pow(-8, 1 / 3, zs[0]))
