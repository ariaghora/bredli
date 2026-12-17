# OSError(errno, strerror, ...): the subclass comes from errno, str() is '[Errno N] message', errno/strerror/filename/args are set
def describe(code: int, text: str) -> str:
    try:
        raise OSError(code, text)
    except FileNotFoundError as e:
        return f"FileNotFoundError {e.errno} {e.strerror} [{e}]"
    except PermissionError as e:
        return f"PermissionError {e.errno} {e.strerror} [{e}]"
    except OSError as e:
        return f"OSError {e.errno} {e.strerror} [{e}]"


for code, text in [(2, "no such file"), (13, "denied"), (17, "exists"), (9999, "unknown")]:
    print(describe(code, text))

try:
    raise OSError(2, "nofile")
except OSError as e:
    print("caught", e.errno, e)

try:
    raise OSError(2, "nofile", "data.txt")
except FileNotFoundError as e:
    print(e.filename, e.args, repr(e))
