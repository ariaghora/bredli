# TypeError: '<' not supported between instances of 'int' and 'str'; == between them is fine
xs = [1, "a", None]
print(xs[0] == xs[1], xs[0] != xs[2], xs[1] == xs[1])
print(xs[0] < 2.5)
print(xs[0] < xs[1])
