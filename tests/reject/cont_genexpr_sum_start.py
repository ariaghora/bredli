# expect-error: sum() takes exactly 1 argument
xs = [1, 2]
print(sum((x for x in xs), 10))
