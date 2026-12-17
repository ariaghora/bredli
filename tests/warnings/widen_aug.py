# Augmented assignment mismatch widens the variable to Value.
# warning: 4: x is declared int at line 3, but float is assigned here [-Wannotation]
x: int = 1
x += 1.5
print(x)
