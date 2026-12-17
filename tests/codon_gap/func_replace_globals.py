# codon_gap: replace a module-level function through globals() using a computed name
def greet():
    return 'hi'


def run():
    return greet()


print(run())


def new_greet():
    return 'hello there'


name = 'gr' + 'eet'
globals()[name] = new_greet
print(run())
