# A failing assert with a str message exits 1 after earlier output
def check(n: int, label: str) -> None:
    assert n % 2 == 0, 'odd value in ' + label
    print('even', n, label)


print('start')
check(4, 'first')
check(10, 'second')
print('about to fail')
check(7, 'third')
print('never printed')
