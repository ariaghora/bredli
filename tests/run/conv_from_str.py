# int() and float() parsing valid numeric text
print(int('42'), int('-17'), int('0'), int('007'), int('+5'), int('-0'))
print(int('9223372036854775807'), int('-9223372036854775807'))
print(float('2.5'), float('1e3'), float('-1.5'), float('.5'), float('5.'), float('1E-3'))
print(float('3'), float('-0.0'), float('0'), float('123456.789'), float('1e16'), float('2.5e-7'))
print(float('0.1') + float('0.2'), int('12') + int('30'), float('1.5') * int('4'))


x: int = int('12')
y: float = float('0.25')
print(x, y, x * y)
print(int('42') + int('8'), float('1.5') * 2, int('100') // 7, float('9') / 4)
print(str(int('5')), str(float('5')), bool(int('0')), bool(float('0.0')), int(float('3.99')), float(int('2')))
