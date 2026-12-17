# ValueError: chr() arg not in range(0x110000)
print(chr(0x10FFFF) > "a")
n = 0x110000
print(chr(n))
