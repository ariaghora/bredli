import errno
import fcntl
import os
import struct
import tempfile
import termios

class FdWrap:
    def __init__(self, fd):
        self._fd = fd
    def fileno(self):
        return self._fd

# F_GETFD / F_SETFD (FD_CLOEXEC) and F_GETFL / F_SETFL (O_NONBLOCK)
r, w = os.pipe()
try:
    ww = FdWrap(r)
    fd_flags = fcntl.fcntl(ww, fcntl.F_GETFD)
    fcntl.fcntl(r, fcntl.F_SETFD, fd_flags | fcntl.FD_CLOEXEC)
    print("cloexec_on:", (fcntl.fcntl(r, fcntl.F_GETFD) & fcntl.FD_CLOEXEC) != 0)
    fcntl.fcntl(r, fcntl.F_SETFD, fd_flags & ~fcntl.FD_CLOEXEC)
    print("cloexec_off:", (fcntl.fcntl(r, fcntl.F_GETFD) & fcntl.FD_CLOEXEC) == 0)

    fl = fcntl.fcntl(r, fcntl.F_GETFL)
    fcntl.fcntl(r, fcntl.F_SETFL, fl | os.O_NONBLOCK)
    print("nonblock_on:", (fcntl.fcntl(r, fcntl.F_GETFL) & os.O_NONBLOCK) != 0, os.get_blocking(r))
    fcntl.fcntl(r, fcntl.F_SETFL, fl & ~os.O_NONBLOCK)
    print("nonblock_off:", (fcntl.fcntl(r, fcntl.F_GETFL) & os.O_NONBLOCK) == 0, os.get_blocking(r))
finally:
    os.close(r)
    os.close(w)

# flock and lockf on a temporary file
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "locktest")
    fd1 = os.open(p, os.O_RDWR | os.O_CREAT, 0o600)
    fd2 = os.open(p, os.O_RDWR)
    try:
        fcntl.flock(fd1, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            fcntl.flock(fd2, fcntl.LOCK_EX | fcntl.LOCK_NB)
            print("flock_conflict: unexpected")
        except BlockingIOError as e:
            print("flock_conflict:", e.errno in (errno.EAGAIN, errno.EWOULDBLOCK))
        fcntl.flock(fd1, fcntl.LOCK_UN)
        fcntl.flock(fd2, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(fd2, fcntl.LOCK_UN)
        print("flock_ok: True")

        fcntl.lockf(fd1, fcntl.LOCK_EX | fcntl.LOCK_NB, 0, 0, 0)
        fcntl.lockf(fd1, fcntl.LOCK_UN)
        print("lockf_ok: True")
    finally:
        os.close(fd1)
        os.close(fd2)

# ioctl TIOCGWINSZ on pty: bytes, mutable bytearray, mutate_flag=False, memoryview
m, sl = os.openpty()
try:
    termios.tcsetwinsize(sl, (25, 80))

    res_bytes = fcntl.ioctl(sl, termios.TIOCGWINSZ, b"\x00" * 8)
    print("ioctl_bytes:", type(res_bytes).__name__, struct.unpack("HHHH", res_bytes)[:2])

    ba = bytearray(8)
    rc = fcntl.ioctl(FdWrap(sl), termios.TIOCGWINSZ, ba)
    print("ioctl_ba:", type(rc).__name__, rc, struct.unpack("HHHH", ba)[:2])

    ba2 = bytearray(8)
    res_nomut = fcntl.ioctl(sl, termios.TIOCGWINSZ, ba2, False)
    print("ioctl_nomut:", type(res_nomut).__name__, struct.unpack("HHHH", res_nomut)[:2], bytes(ba2) == b"\x00" * 8)

    ba3 = bytearray(8)
    mv = memoryview(ba3)
    rc3 = fcntl.ioctl(sl, termios.TIOCGWINSZ, mv)
    print("ioctl_mv:", rc3, struct.unpack("HHHH", ba3)[:2])
finally:
    os.close(m)
    os.close(sl)

# Errors
try:
    fcntl.fcntl(-1, fcntl.F_GETFD)
except ValueError:
    print("neg_fd: ValueError")
try:
    fcntl.fcntl(99999, fcntl.F_GETFD)
except OSError as e:
    print("bad_fd:", e.errno == errno.EBADF)
