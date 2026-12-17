# bit_length through a Value receiver now matches python3 (F4 TM_INT / F13 big ints)
def ident(x):
    return x


print(ident(255).bit_length())
