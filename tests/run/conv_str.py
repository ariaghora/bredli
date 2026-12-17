# str() on ints, floats, bools, None and str; concatenation of results
print(str(42), str(-7), str(0), str(1_000_000), str(-0))
print(str(True), str(False), str(None))
print(str(1.5), str(-2.5), str(0.0), str(-0.0), str(100.0), str(1e16), str(1e-5))
print(str('x'), str(''), str('hello world'), str('tab\there'))
print(str(9223372036854775807), str(-9223372036854775807 - 1))
print(len(str(12345)), len(str(-12345)), len(str(1.5)), len(str(None)), len(str(True)))
print('n=' + str(5) + ', f=' + str(2.5) + ', b=' + str(False) + ', z=' + str(None))
print(str(1 + 2), str(2 * 3.0), str(7 // 2), str(7 / 2), str(not 0), str(3 < 4))
print(str(str(str(9))), str(len('abc')) + str(len('')))


def describe(n: int) -> str:
    return str(n) + ' is ' + str(n % 2 == 0)


print(describe(4), describe(-3), describe(0))
print(str(None) == 'None', str(1) == '1', str(1.0) == '1.0', str(True) == 'True')
