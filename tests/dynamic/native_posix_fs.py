# posix file-system and process functions that os.py needs (C in CPython)
import posix

base = "/tmp/canopy_posix_fs_test"
for d in (base + "/sub", base + "/sub2", base):
    try:
        posix.rmdir(d)
    except OSError:
        pass

posix.mkdir(base)
posix.mkdir(base + "/sub")
try:
    posix.mkdir(base)
except FileExistsError as e:
    print("exists", e.errno, e.strerror, e.filename)
    print(type(e).__name__)
    print(e)

st = posix.stat(base)
print(type(st).__name__)
print((st.st_mode & 0o170000) == 0o040000)
print(st.st_size >= 0, st.st_nlink >= 1)
print(st.st_uid == posix.getuid())
print(isinstance(st.st_mtime, float), isinstance(st.st_mtime_ns, int))
print(posix.stat("/bin/sh").st_size > 0)
print(posix.lstat("/bin/sh").st_size > 0)

posix.rename(base + "/sub", base + "/sub2")
print(posix.stat(base + "/sub2").st_mode == st.st_mode)
try:
    posix.stat(base + "/sub")
except FileNotFoundError as e:
    print("missing", e.errno, e.strerror, e.filename)
    print(e)

print(posix.getcwd() == posix.getcwdb().decode())
print(posix.fspath("abc"), posix.fspath(b"abc"))
try:
    posix.fspath(3)
except TypeError as e:
    print(e)

names = []
it = posix.scandir(base)
for ent in it:
    names.append(ent.name)
    print(ent.name, ent.is_dir(), ent.is_file(), ent.is_symlink(), ent.path == base + "/" + ent.name)
print(len(names))

try:
    posix.readlink(base + "/sub2")
except OSError as e:
    print("readlink", type(e).__name__, e.errno, e.strerror)

try:
    posix.rmdir(base + "/nope")
except OSError as e:
    print(type(e).__name__, e.errno, e.strerror)

print(posix.waitstatus_to_exitcode(0), posix.waitstatus_to_exitcode(3 << 8), posix.waitstatus_to_exitcode(9))
print(posix.WIFSTOPPED(0), posix.WIFSTOPPED(0x137f))
print(posix.O_RDONLY, posix.O_NONBLOCK)
print(posix.error is OSError)

posix.rmdir(base + "/sub2")
posix.rmdir(base)
