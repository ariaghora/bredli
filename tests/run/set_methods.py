# add, remove, discard, pop, clear and the order they leave behind
s: set[int] = set()
for i in range(30):
    s.add(i * 13 % 50)
print(s)
for i in range(0, 30, 2):
    s.discard(i * 13 % 50)
print(s)
s.discard(1000)
for k in list(s)[:5]:
    s.remove(k)
print(s)
for i in range(40, 70):
    s.add(i)
print(s, len(s))
popped = []
for i in range(10):
    popped.append(s.pop())
print(popped)
print(s)
s.add(12345)
print(s.pop(), s.pop(), s.pop())
s.clear()
print(s, len(s))
s.add(1)
s.add(2)
print(s)
q = {5, 6, 7}
while q:
    print(q.pop(), len(q))
r = set(range(8))
r.discard(3)
r.discard(3)
r.add(3)
r.add(11)
print(r)
for n in range(20):
    r.add(n)
    r.discard(n + 5)
print(r)
r.add(1)
r.discard(2)
r.update([1])
print(r)
