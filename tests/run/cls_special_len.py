# The special method __len__ and len() / truth of an instance.
class Bag:
    def __len__(self) -> int:
        return 3


print(len(Bag()))
