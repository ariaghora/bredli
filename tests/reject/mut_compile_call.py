# expect-error: compile is banned
code = compile('1 + 2', 'source', 'eval')
print(code is None)
