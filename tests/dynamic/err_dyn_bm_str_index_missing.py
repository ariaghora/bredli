# str.index of a missing substring through a Value receiver: ValueError
class K:
    def index(self) -> int:
        return 0


ss = ['abc', 'xyz']
print(ss[0].index('c'))
print(ss[1].index('z'))
print(ss[1].index('c'))
