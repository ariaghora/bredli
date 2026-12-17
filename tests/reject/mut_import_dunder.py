# expect-error: '__import__' is not supported
mod = __import__('math')
print(mod is None)
