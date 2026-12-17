# An uncaught user-defined exception ends the program with exit code 1.
class ConfigError(Exception):
    def __init__(self, key: str) -> None:
        super().__init__("bad key: " + key)
        self.key = key


def load(key: str) -> int:
    if key == "x":
        raise ConfigError(key)
    return 1


print(load("a"))
print(load("x"))
print("not reached")
