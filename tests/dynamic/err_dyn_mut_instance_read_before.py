class Point:
    def __init__(self, x):
        self.x = x


p = Point(1)
p.z = 3
print(p.z)
q = Point(2)
print(q.x)
print(q.z)
print('unreachable')
