# functions annotated -> None with side effects, nested calls and early exit
def say(msg: str) -> None:
    print('say:', msg)


def say_many(msg: str, n: int) -> None:
    for i in range(n):
        say(msg + str(i))


def maybe(n: int) -> None:
    if n % 2 == 0:
        return
    say('odd ' + str(n))


def fall_off(n: int) -> None:
    if n > 0:
        print('positive')


say('start')
say_many('item', 3)
for i in range(5):
    maybe(i)
fall_off(1)
fall_off(-1)
say('')
say_many('never', 0)
say_many('neg', -2)
say('end')
