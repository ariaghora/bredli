# codon_gap: a function returns different types on different branches
def pick(n):
    if n < 0:
        return 'negative'
    if n == 0:
        return 0
    return n * 1.5


for n in [-1, 0, 4]:
    r = pick(n)
    print(n, repr(r), type(r).__name__)
