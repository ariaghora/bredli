# expect-error: hasattr() takes exactly 2
class Point:
    pass


p = Point()
print(hasattr(p))
