# expect-exit: 1
# expect-stdout: before
# expect-stderr: FileNotFoundError: [Errno 2] No such file or directory: 'missing.txt'
print("before")
raise OSError(2, "No such file or directory", "missing.txt")
