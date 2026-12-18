import errno
import os
import pty
import termios
import tty

print("exc_hier:", issubclass(termios.error, Exception), issubclass(termios.error, OSError))

# Negative fd -> ValueError; bad fd -> termios.error(EBADF, ...)
try:
    termios.tcgetattr(-1)
except ValueError:
    print("neg_fd: ValueError")

try:
    termios.tcgetattr(99999)
except termios.error as e:
    print("bad_fd:", e.args[0] == errno.EBADF, isinstance(e.args[1], str) and len(e.args[1]) > 0)

class FdWrap:
    def __init__(self, fd):
        self._fd = fd
    def fileno(self):
        return self._fd

m, sl = pty.openpty()
try:
    w = FdWrap(sl)
    orig = termios.tcgetattr(w)
    print("attr_shape:", len(orig), len(orig[6]) == termios.NCCS)
    print("canon_cc_types:", isinstance(orig[6][termios.VMIN], bytes), isinstance(orig[6][termios.VTIME], bytes))

    # tcsetwinsize / tcgetwinsize
    termios.tcsetwinsize(sl, (40, 120))
    print("winsize:", termios.tcgetwinsize(w))

    # tty.setcbreak -> non-canonical, ECHO cleared, VMIN/VTIME are ints
    saved1 = tty.setcbreak(sl, termios.TCSANOW)
    cb = termios.tcgetattr(sl)
    print("cbreak:", (cb[3] & termios.ICANON) == 0, (cb[3] & termios.ECHO) == 0,
          type(cb[6][termios.VMIN]).__name__, cb[6][termios.VMIN],
          type(cb[6][termios.VTIME]).__name__, cb[6][termios.VTIME])

    # tty.setraw -> OPOST/ICANON/ECHO/ISIG cleared
    tty.setraw(sl, termios.TCSANOW)
    rw = termios.tcgetattr(sl)
    print("raw:", (rw[1] & termios.OPOST) == 0, (rw[3] & termios.ISIG) == 0,
          (rw[3] & termios.ICANON) == 0, (rw[2] & termios.CSIZE) == termios.CS8)

    # Restore original settings and verify round-trip
    termios.tcsetattr(sl, termios.TCSANOW, saved1)
    restored = termios.tcgetattr(sl)
    print("restored:", restored == orig)

    # tcflush, tcdrain, tcflow
    termios.tcflush(sl, termios.TCIOFLUSH)
    termios.tcdrain(sl)
    termios.tcflow(sl, termios.TCOON)
    print("ops_ok: True")
finally:
    os.close(m)
    os.close(sl)
