# GC stress test: reference cycles, closures, generators, and runtime classes surviving GC churn.

class Node:
    def __init__(self, v):
        self.v = v
        self.other = None


def make_closure(base):
    box = [base]
    def inc(delta):
        box[0] += delta
        return box[0]
    return inc


def count_gen(start, step):
    cur = start
    while True:
        yield cur
        cur += step


# Keep a live cycle, closure, generator, and runtime-created class instance across heavy churn.
live_a = Node(100)
live_b = Node(200)
live_a.other = live_b
live_b.other = live_a

live_fn = make_closure(50)
live_gen = count_gen(10, 5)
first_val = next(live_gen)


def make_local_obj():
    class LocalBox:
        def __init__(self, label):
            self.label = label
    return LocalBox("local_alive")


live_local = make_local_obj()

# Churn cycles, closures, and short-lived generators (>12 MB total).
tot = 0
for i in range(40000):
    a = Node(i)
    b = Node(i + 1)
    a.other = b
    b.other = a
    tot += a.other.v
    if i % 20 == 0:
        f = make_closure(i)
        tot += f(1)
        g = count_gen(i, 1)
        tot += next(g)

print(tot)
print(live_a.v, live_a.other.v, live_b.other.v)
print(live_fn(7), live_fn(3))
print(first_val, next(live_gen), next(live_gen))
print(live_local.label)
