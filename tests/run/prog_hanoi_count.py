# towers of hanoi with 4 discs: print every move and count them
def hanoi(n: int, src: str, dst: str, via: str) -> int:
    if n == 0:
        return 0
    c: int = hanoi(n - 1, src, via, dst)
    print('move disc', n, 'from', src, 'to', dst)
    return c + 1 + hanoi(n - 1, via, dst, src)


def moves(n: int) -> int:
    if n == 0:
        return 0
    return 2 * moves(n - 1) + 1


print('moves:', hanoi(4, 'A', 'C', 'B'))
print('formula:', moves(4))
print('one disc:', hanoi(1, 'X', 'Y', 'Z'))
print('zero discs:', hanoi(0, 'X', 'Y', 'Z'))
for n in range(0, 11, 2):
    print(n, moves(n), moves(n) == 2 ** n - 1)
print(moves(40), moves(62))
