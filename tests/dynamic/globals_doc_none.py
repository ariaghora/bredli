# globals()['__doc__'] is None when the first statement is not a str literal (a later str is no docstring)
x = 1
print(globals()["__doc__"])
"not a docstring"
print(globals()["__doc__"] is None)
