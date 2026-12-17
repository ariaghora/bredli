def f(alpha, *, beta=0):
    return alpha + beta


print(f(1, beta=2))
print(f(1, bta=2))
print("not reached")
