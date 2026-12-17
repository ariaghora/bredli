# expect-error: surrogate
x: str = 'a\U0000dfffb'
print(len(x))
