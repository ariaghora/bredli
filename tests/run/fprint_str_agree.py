# str(float) must agree with print(float) and with concatenation
def show(x: float) -> None:
    s: str = str(x)
    print(s, len(s), s == str(x))
    print(x)


show(0.1 + 0.2)
show(1e16)
show(1e15)
show(-0.0)
show(5e-324)
show(1.5)
show(100.0)
show(1 / 3)
show(2.5e-7)
show(123456789.125)
print('x=' + str(0.5) + ';y=' + str(-2.0) + ';z=' + str(1e100))
print(str(1.0 * 3), str(7 / 2), str(2 ** 0.5))
