# expect-error: the builtin 'dir'
class Point:
    pass


print(len(dir(Point())) > 0)
