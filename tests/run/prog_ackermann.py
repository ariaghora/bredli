# ackermann function with small arguments, and a call counter by return value
def ack(m: int, n: int) -> int:
    if m == 0:
        return n + 1
    if n == 0:
        return ack(m - 1, 1)
    return ack(m - 1, ack(m, n - 1))


def ack_calls(m: int, n: int) -> int:
    if m == 0:
        return 1
    if n == 0:
        return 1 + ack_calls(m - 1, 1)
    return 1 + ack_calls(m, n - 1) + ack_calls(m - 1, ack(m, n - 1))


print(ack(2, 3))
print(ack(3, 3))
print(ack(0, 0), ack(1, 1), ack(1, 5), ack(2, 2), ack(3, 0), ack(3, 1))
for m in range(3):
    line: str = ''
    for n in range(6):
        line += str(ack(m, n)) + ' '
    print('m =', m, ':', line)
print(ack_calls(2, 3), ack_calls(3, 3))
print(ack(3, 5), ack(3, 6))
