# expect-error: Missing
class Point:
    pass


def show(p: Missing) -> int:
    return 1


print(show(Point()))
