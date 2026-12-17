# expect-error: unsupported operand type(s) for |: 'set' and 'list'
s = {1, 2}
print(s | {3})
print(s | [3])
