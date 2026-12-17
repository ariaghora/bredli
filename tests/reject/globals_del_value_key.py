# expect-error: deleting a global through it is not supported
k = [1]
del globals()[k[0]]
