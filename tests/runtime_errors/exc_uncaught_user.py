# expect-exit: 1
# expect-stdout: before
# expect-stderr: ConfigError: bad key
class ConfigError(Exception):
    pass


print("before")
raise ConfigError("bad key")
