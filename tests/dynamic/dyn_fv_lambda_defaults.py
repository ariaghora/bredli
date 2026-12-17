# lambdas with constant defaults
scale = lambda x, k=2: x * k
name = lambda who="you": "hi " + who
print(scale(3), scale(3, 4), scale("ab"), scale(1.5, 2))
print(name(), name("bob"))
