x = 1
for i in range(6):
    print(repr(x), type(x).__name__)
    if i == 0:
        x = x + 0.5
    elif i == 1:
        x = 'v' + str(x)
    elif i == 2:
        x = [x, x]
    elif i == 3:
        x = (len(x), None)
    else:
        x = {'k': x}
print(x)
