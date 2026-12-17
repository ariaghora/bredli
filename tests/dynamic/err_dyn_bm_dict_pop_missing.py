# dict.pop of a missing key without default through a Value receiver: KeyError
class K:
    def pop(self) -> int:
        return 0


ds = [{'a': 1}]
print(ds[0].pop('a'))
print(ds[0].pop('a'))
