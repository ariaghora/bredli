# codon_gap: inside a function, one unannotated local holds values of different types over time
def f(n):
    x = n
    print(x, type(x).__name__)
    x = 'text' + str(n)
    print(x, type(x).__name__)
    x = n * 0.5
    print(x, type(x).__name__)
    return x


print(f(4))
