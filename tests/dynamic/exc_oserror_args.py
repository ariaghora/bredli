# OSError(errno, strerror[, filename[, winerror[, filename2]]]) behaves like CPython: OSError itself becomes the subclass errno names,
# str() is '[Errno N] strerror[: filename]', and errno, strerror, filename, filename2 and args are set (portable errno numbers only)
def show(label, e):
    print(label, type(e).__name__, e.args, "|", e, "|", repr(e))
    print("   ", e.errno, e.strerror, e.filename, e.filename2)


show("plain", OSError(2, "nofile"))
show("file", OSError(2, "nofile", "a.txt"))
show("two files", OSError(13, "denied", "a.txt", None, "b.txt"))
show("winerror slot", OSError(13, "denied", "a.txt", 5, "b.txt"))
show("eperm", OSError(1, "not permitted"))
show("eexist", OSError(17, "exists", "x"))
show("esrch", OSError(3, "no process"))
show("eintr", OSError(4, "interrupted"))
show("echild", OSError(10, "no child"))
show("enotdir", OSError(20, "not a directory"))
show("eisdir", OSError(21, "is a directory"))
show("unknown errno", OSError(9999, "unknown"))
show("message only", OSError("just a message"))
show("no args", OSError())
show("six args", OSError(1, 2, 3, 4, 5, 6))
show("float errno", OSError(2.0, "float"))
show("none none", OSError(None, None))
show("bool errno", OSError(True, "bool"))
show("direct subclass", FileNotFoundError(2, "direct"))
show("subclass one arg", FileNotFoundError("only a message"))
show("subclass not remapped", PermissionError(2, "stays", "f"))
show("deeper subclass", ConnectionResetError(7, "reset", "peer"))
show("blocking", BlockingIOError(11, "would block", 5))
show("blocking name", BlockingIOError(11, "would block", "name"))
print(BlockingIOError(11, "would block", 5).characters_written)


def kind(e):
    return type(e).__name__, isinstance(e, FileNotFoundError), isinstance(e, PermissionError), isinstance(e, OSError)


try:
    raise OSError(2, "nofile")
except FileNotFoundError as e:
    print("caught FileNotFoundError", e.errno, e, kind(e))

try:
    raise OSError(13, "denied", "f.txt")
except (FileNotFoundError, FileExistsError):
    print("wrong clause")
except PermissionError as e:
    print("caught PermissionError", e.filename, e)

try:
    raise OSError(9999, "other")
except FileNotFoundError:
    print("wrong clause")
except OSError as e:
    print("caught OSError", type(e).__name__, e.errno)


class Mine(OSError):
    pass


class WithInit(OSError):
    def __init__(self, code, text):
        super().__init__(code, text, "file.txt")
        self.extra = code * 2


class NoSuper(OSError):
    def __init__(self, x):
        self.x = x


show("Mine", Mine(2, "mine"))
w = WithInit(2, "init")
show("WithInit", w)
print(w.extra)
n = NoSuper(5)
show("NoSuper", n)
print(n.x)

e = OSError(2, "nofile")
e.errno = 5
e.filename = "f"
e.strerror = "changed"
print(e.errno, e.strerror, e.filename, e, e.args)
e2 = OSError("one arg")
e2.errno = 7
print(e2, e2.errno, e2.strerror)
