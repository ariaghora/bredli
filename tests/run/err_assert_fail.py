# A passing assert is silent, a failing assert exits 1 after earlier output
def check(n: int) -> None:
    assert n > 0
    print('ok', n)


print('start')
check(5)
assert 1 + 1 == 2
print('passed one')
check(0)
print('never printed')
