# any / all over generator expressions: the loop is fused into the consumer and leaves at the first deciding item
hits = 0
for k in range(200):
    if any(i == 40000 + k for i in range(1000000)):
        hits += 1
print(hits)
print(any(i < 0 for i in range(3000000)), all(i >= 0 for i in range(3000000)))
