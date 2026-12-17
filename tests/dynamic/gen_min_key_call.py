def pick() -> int:
    return 0


print(min((x for x in range(3)), default=pick()))
