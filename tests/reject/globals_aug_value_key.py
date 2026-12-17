# expect-error: augmented assignment through it is not supported
k = [1]
globals()[k[0]] += 1
