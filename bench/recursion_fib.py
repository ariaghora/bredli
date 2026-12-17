# recursion: naive fib(37) and Ackermann(2, 300) / (3, 6), function calls only
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def ack(m: int, n: int) -> int:
    if m == 0:
        return n + 1
    if n == 0:
        return ack(m - 1, 1)
    return ack(m - 1, ack(m, n - 1))


print(fib(37))
print(ack(2, 300), ack(3, 6))
