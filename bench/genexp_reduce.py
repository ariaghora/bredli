# reductions over generator expressions: sum / min / max fused into the consumer's loop (no list of the items is built)
total = 0
for r in range(5):
    total += sum(i * i % 7 for i in range(1000000))
print(total)
print(max(i % 1013 for i in range(3000000)), min(i % 1013 - 5 for i in range(3000000)))
print(sum(len(w) for w in ["alpha", "beta", "gamma"] * 100000))
print(sum(x * 0.5 for x in range(2000000)))
