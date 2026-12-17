values = [7, 2]
print(divmod(values[0], values[1]))
mixed = [7.5, -2, 3]
print(divmod(mixed[0], mixed[1]), divmod(mixed[1], mixed[2]), divmod(mixed[2], mixed[0]))
big = [2**70, 12345]
print(divmod(big[0], big[1]), divmod(-big[0], big[1]))
