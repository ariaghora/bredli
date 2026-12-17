# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
total = 0
for i in range(3):
    total += 1000000000
print(total)
big = 9223372036854775807
print("done")
big += total
print(big)
