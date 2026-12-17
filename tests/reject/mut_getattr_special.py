# expect-error: special method '__getattr__' is not supported
class Lazy:
    def __getattr__(self, name: str) -> int:
        return 7


print(Lazy().anything)
