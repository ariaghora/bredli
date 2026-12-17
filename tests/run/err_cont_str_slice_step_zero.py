# ValueError: slice step cannot be zero on a str
s = "abc"
print(s[::2])
z = 0
print(s[1:2:z])
