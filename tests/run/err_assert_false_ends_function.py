# the assertion at the end of a typed function fails at run time with exit code 1
def kind(x: int) -> str:
    if x == 0:
        return 'zero'
    elif x > 0:
        return 'positive'
    else:
        assert False, 'negative'


print(kind(0), kind(5))
print(kind(-1))
print('not reached')
