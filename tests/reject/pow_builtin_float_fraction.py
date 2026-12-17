# expect-error: ** with a float operand needs
# python3 prints a complex number here; canopy has no complex type, so pow() follows the rule of `**` (docs/GAPS.md)
print(pow(-8, 1 / 3))
