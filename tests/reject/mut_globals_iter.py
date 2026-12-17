# expect-error: globals() is only supported as globals()[name]
count = 5
for key in globals():
    print(key == 'count')
