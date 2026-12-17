# expect-error: globals() is only supported as globals()[name]
count = 1
table = globals()
print(len(table) > 0)
