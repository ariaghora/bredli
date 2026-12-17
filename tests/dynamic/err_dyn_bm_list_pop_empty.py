# list.pop() of an empty list through a Value receiver: IndexError
class K:
    def pop(self) -> int:
        return 0


xs = [[1, 2], []]
print(xs[0].pop())
print(xs[1].pop())
