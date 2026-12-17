# TypeError: ord() expected string of length 1, but list found
xs = ["a", [1]]
print(ord(xs[0]))
print(ord(xs[1]))
