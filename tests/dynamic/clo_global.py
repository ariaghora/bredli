count = 0


def bump(n=1):
    global count
    count += n


class Counter:
    def bump(self) -> None:
        global count
        count += 1


bump()
bump(5)
Counter().bump()
print(count)


def nested():
    def inner():
        global count
        count = 100

    inner()


nested()
print(count)
