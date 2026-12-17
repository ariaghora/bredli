# `import os` compiles CPython's own Lib/os.py, genericpath.py and posixpath.py on top of the native posix core
import os

print(os.name, os.sep, os.linesep == "\n", os.curdir, os.pardir, os.path.join("a", "b"))
print(os.path.basename("/x/y.txt"), os.path.splitext("a/b.c"), os.path.normpath("a//b/../c"))
print(os.fsencode("abc"), os.fsdecode(b"abc"))
print("HOME" in os.environ, type(os.environ.get("HOME")).__name__)
print(os.getcwd() == os.path.abspath("."))
print(os.path.exists("/tmp"), os.path.isdir("/tmp"), os.path.isfile("/tmp"))
