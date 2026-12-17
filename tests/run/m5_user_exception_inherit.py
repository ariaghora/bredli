# User exceptions that inherit from each other.
class AppError(Exception):
    pass


class ConfigError(AppError):
    def __init__(self, key: str, code: int) -> None:
        super().__init__("bad key " + key)
        self.key = key
        self.code = code


class PlainError(AppError):
    pass


def load(key: str) -> int:
    if key == "":
        raise PlainError("no key")
    if key != "ok":
        raise ConfigError(key, len(key))
    return 1


for k in ["ok", "abc", ""]:
    try:
        print(load(k))
    except ConfigError as e:
        print("config", e, e.key, e.code, isinstance(e, AppError))
    except AppError as e:
        print("app", e, type(e).__name__)

try:
    load("zz")
except AppError as e:
    print("caught by base:", e, issubclass(type(e), ConfigError))
