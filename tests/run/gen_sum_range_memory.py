# a reduction over a generator expression runs in constant memory: sum, min, max, any and all never build the items
# (the compiled program is capped at 64 MB: the 10**8 integers of the sum would need 1.6 GB as a list)
# max-mem-mb: 64
# max-seconds: 10
print(sum(x for x in range(100000000)))
print(max(x % 1000 for x in range(20000000)), min(x - 5 for x in range(20000000)))
print(any(x < 0 for x in range(20000000)), all(x >= 0 for x in range(20000000)))
