# a typed function whose last branch is `assert False` never falls off its end: no "missing return" error
def sign(x: int) -> str:
    if x == 0:
        return 'zero'
    elif x > 0:
        return 'positive'
    elif x < 0:
        return 'negative'
    else:
        assert False, 'unreachable'


def pick(flag: int) -> int:
    while True:
        if flag > 3:
            return flag
        flag += 1
    assert 0


print(sign(0), sign(5), sign(-5))
print(pick(0))
