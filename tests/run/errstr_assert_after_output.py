# prints several lines, then a failing assert: stdout kept, exit code 1
def check(n: int) -> None:
    assert n >= 0
    print('checked', n)


print('start')
print('a', 'b', sep='-', end='')
print(' continued')
name: str = 'canopy'
print(name + '!', len(name))
check(5)
check(0)
print('before failure')
assert len(name) == 3
print('never printed')
