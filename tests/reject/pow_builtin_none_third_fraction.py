# expect-error: ** with a float operand needs
# pow(a, b, None) is pow(a, b): python3 prints a complex number here, so the three-argument form with None follows the rule of `**` too
print(pow(-8, 1 / 3, None))
