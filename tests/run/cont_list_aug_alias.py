# list += extends the list in place, so an alias sees the change; xs = xs + ys makes a new list
xs: list[int] = [1]
ys = xs
xs += [2, 3]
print(ys, xs)
xs *= 2
print(ys, xs)
zs = xs
xs = xs + [9]
print(zs, xs)
zs.append(5)
print(zs, xs)
