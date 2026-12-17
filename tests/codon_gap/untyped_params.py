# codon_gap: unannotated parameters called with several argument types
def add(a, b):
    return a + b


print(add(1, 2))
print(add(1.5, 2))
print(add('ab', 'cd'))
print(add([1], [2, 3]))
