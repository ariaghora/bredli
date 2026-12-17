# -Wmixed: an untyped variable that holds int and str becomes a tagged value.
# flag: -Wmixed
# warning: 5: variable 'x' holds int and str, so it is stored as a tagged value and access is slower [-Wmixed]
x = 1
x = "two"
print(x)
