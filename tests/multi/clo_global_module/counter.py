total = 0


def tick():
    global total
    total += 1


def make_counter(start):
    n = start

    def inc():
        nonlocal n
        global total
        n += 1
        total += 100
        return n

    return inc
