# expect-error: unexpected keyword argument 'sepp'
s: str = "a,b"
print(s.split(sepp=","))
