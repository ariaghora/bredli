# `a is b` the checker can decide: lists, dicts, sets, instances, bools and None are compared by identity, and a variable is itself
class Node:
    pass


def identity(a: Node, b: Node) -> bool:
    return a is b


nan = float("nan")
word = "hello"
pair = (1, 2)
big = 10**6
print(nan is nan, nan is not nan)
print(big is big, word is word, pair is pair)
t = True
f = False
print(t is t, t is f, t is not f, t is True, f is True)
xs = [1]
ys = [1]
print(xs is xs, xs is ys, xs is not ys)
d1 = {1: 2}
d2 = {1: 2}
print(d1 is d1, d1 is d2, d1 is not d2)
s1 = {1}
s2 = {1}
print(s1 is s1, s1 is s2)
n1 = Node()
n2 = Node()
print(n1 is n1, n1 is n2, identity(n1, n1), identity(n1, n2))
