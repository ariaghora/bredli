# micro-benchmark of try / except entry and of raising: setjmp (or _setjmp) runs on every entry into a try block
class Odd(Exception):
    pass


def risky(i: int) -> int:
    if i % 100 == 99:
        raise Odd('odd')
    return i


def run(n: int) -> int:
    acc = 0
    for i in range(n):
        try:
            acc += risky(i)
        except Odd:
            acc -= 1
        try:
            acc += i & 7
        finally:
            acc += 1
    return acc


print(run(20000000))
