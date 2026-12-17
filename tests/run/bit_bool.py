# bool operands: & | ^ keep bool for two bools and give int otherwise; >> gives int
print(True & False, True | False, True ^ True, True & True, False | False, False ^ True)
print(True | 2, True & 3, True ^ 2, 2 | True, 3 & True, 2 ^ True, True & 1, 1 & True, True ^ 1)
print(True >> 1, True >> 0, False >> 5, 1 >> True, 6 >> True)
x: bool = True
y: bool = False
z: bool = x & y
w: bool = x | y
v: bool = x ^ y
print(z, w, v, x & y == False, x | y == True)
t: int = True | 2
print(t, str(True & True), str(True | 4), int(True & False) + 1)
print((True & True) + 1, True & True + 1, True ^ True ^ True, x & y | x)
