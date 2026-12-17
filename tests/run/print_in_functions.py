# print called from several functions in a call chain, output ordering
def shout(s: str) -> None:
    print(s + '!')


def twice(s: str) -> None:
    shout(s)
    shout(s)


def count_to(n: int) -> None:
    for i in range(1, n + 1):
        print(i, end=' ')
    print()


def show(label: str, v: int) -> int:
    print(label, v, sep='=')
    return v


twice('hi')
count_to(5)
count_to(0)
total: int = show('a', 1) + show('b', 2) + show('c', 3)
print('total', total)
print(show('x', 10), show('y', 20))
print('done')
