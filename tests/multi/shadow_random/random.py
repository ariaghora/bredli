# a user module named random: the script directory comes first, as in CPython
print("user random init", __name__)
value = 123


def roll(n: int) -> int:
    return n * 7
