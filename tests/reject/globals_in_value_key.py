# expect-error: globals() is only supported as globals()[name]
k = [1]
print(k[0] in globals())
