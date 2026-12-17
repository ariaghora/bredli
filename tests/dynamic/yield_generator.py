def gen(n: int) -> int:
    yield n


print(1)
print(list(gen(7)))
print(type(gen(1)).__name__)
