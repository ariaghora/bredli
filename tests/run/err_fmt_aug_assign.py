# TypeError from `s %= x` on a str variable
s: str = "%d-%d"
s %= (1, 2)
print(s)
t: str = "%d-%d"
t %= 1
print("unreachable")
