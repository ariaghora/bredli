# expect-error: globals() is only supported as globals()[name]
count = 5
print(globals().get('count'))
