# expect-error: depends on CPython's object caching
# a 1-character str is not always the cached one: 'ab'.replace('ab', 'a') builds a new object
v = ["ab".replace("ab", "a")][0]
print(v is "a")
