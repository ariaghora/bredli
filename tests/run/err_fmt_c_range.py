# OverflowError: format argument: %c argument not in range(0x110000)
print("%c" % 0x10FFFF == "%c" % 0x10FFFF)
print("%c" % 0x110000)
print("unreachable")
