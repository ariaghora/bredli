# expect-error: 'enumerate' object is not reversible
xs = [1, 2]
for p in reversed(enumerate(xs)):
    print(p)
