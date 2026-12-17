# list.sort() of incomparable elements through a Value receiver: TypeError, exit 1, nothing printed after it
class K:
    def sort(self) -> int:
        return 0


xs = [[3, 1, 2], [1, 'a']]
xs[0].sort()
print(xs[0])
xs[1].sort()
print('not reached')
