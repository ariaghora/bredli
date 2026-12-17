# F13, arbitrary-precision ints: this program used to be rejected (tests/reject/int_literal_too_big.py, "integer literal"); it now prints what python3 prints.
x: int = 9223372036854775808
print(x)
