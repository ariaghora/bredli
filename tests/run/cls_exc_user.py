# A user-defined exception class: raising it and catching it by class and by base.
class AppError(Exception):
    pass


class ConfigError(AppError):
    def __init__(self, key: str, code: int = 1) -> None:
        super().__init__("bad config: " + key)
        self.key = key
        self.code = code


class Quiet(AppError):
    def __str__(self) -> str:
        return "quiet!"


def load(key: str) -> int:
    if key == "":
        raise ConfigError("<empty>", code=7)
    if key == "q":
        raise Quiet()
    if key == "plain":
        raise AppError("plain", 5)
    return len(key)


for k in ["abc", "", "q", "plain"]:
    try:
        print(load(k))
    except ConfigError as e:
        print("config", e, e.key, e.code, e.args, repr(e))
    except AppError as e:
        print("app", e, e.args, repr(e), type(e).__name__)
    finally:
        print("done", k)
print(issubclass(ConfigError, Exception), isinstance(ConfigError("x"), AppError))
try:
    raise ConfigError("k") from None
except AppError as e:
    print(e.__suppress_context__, e.__cause__)
