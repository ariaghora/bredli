# expect-error: got multiple values for argument 'sep'
s: str = "a,b"
print(s.split(",", sep=","))
