# a failing assert inside a loop, after some output has been printed
def limit_check(i: int, limit: int) -> None:
    assert i * i < limit


lines: str = ''
for i in range(10):
    limit_check(i, 30)
    lines += str(i) + ' '
    print('ok', i, lines)
print('unreachable')
