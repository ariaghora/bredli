# ZeroDivisionError on values of unknown type: / // % with a zero divisor, int and float
xs = [7, 0, 2.5, 0.0]
print(xs[0] / xs[2], xs[0] // xs[2], xs[0] % xs[2])
print(xs[0] // xs[1])
