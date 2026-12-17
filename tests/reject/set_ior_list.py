# expect-error: unsupported operand type(s) for |
s = {1, 2}
s |= {3}
print(s)
s |= [4]
print('unreachable')
