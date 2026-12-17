# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print(int('9223372036854775807'))
print(int('-9223372036854775808'))
print('before')
print(int('99999999999999999999'))
print('after')
