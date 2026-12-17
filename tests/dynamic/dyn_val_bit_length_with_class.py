# bit_length through a Value receiver now matches python3 (F4 TM_INT / F13 big ints)
class A:
    pass


v = [1, "a", A()]
print(v[0].bit_length())
