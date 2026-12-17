# recursion with unannotated parameters and return values, with int and float arguments
def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)


def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def count_down(n):
    if n == 0:
        return [0]
    return [n] + count_down(n - 1)


def power(base, e):
    if e == 0:
        return 1
    return base * power(base, e - 1)


print(fact(5), fact(10), fact(1))
print(fact(4.0))
print(fib(15), fib(1))
print(count_down(4))
print(power(2, 10), power(1.5, 3), power(True, 5))
