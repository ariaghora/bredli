# int() / float() of string literals: surrounding whitespace, signs, underscores, leading zeros
print(int(' 42'), int('42 '), int('  -7  '), int('\t+8\n'), int('\n\r\x0b\x0c 9 \t'))
print(int('+0'), int('-0'), int('00'), int('-007'), int('1_000'), int('1_0_0'), int('-1_2'))
print(int('9223372036854775807'), int('-9223372036854775808'), int('0000000000000000000000000012'))
print(float(' 1.5'), float('2.5\n'), float('\t-3.25 '), float('+.5'), float('-5.'), float('+0'))
print(float('1_0.5'), float('1_0.5_5'), float('1e1_0'), float('0_1.0'), float('1_000_000.0'))
print(int('-0') + 1, float('-0') + 0.0, str(int(' 5 ')), str(float(' 5 ')))
