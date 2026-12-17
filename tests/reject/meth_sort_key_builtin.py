# expect-error: cannot be used as a value
xs: list[str] = ["bb", "a"]
xs.sort(key=len)
print(xs)
