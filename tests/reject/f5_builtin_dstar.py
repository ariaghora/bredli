# expect-error: star arguments (*xs or **d) in a call of the builtin 'print'
kw = {'sep': '-'}
print(1, 2, **kw)
