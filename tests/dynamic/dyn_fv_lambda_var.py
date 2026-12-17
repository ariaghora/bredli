# lambdas stored in variables
sq = lambda x: x * x
add = lambda a, b: a + b
print(sq(7), add(2, 3), add("a", "b"), sq(1.5))
inc = lambda n: n + 1
print(inc(inc(inc(0))))
