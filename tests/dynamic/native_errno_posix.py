import errno
from errno import ELOOP, ENOTDIR
import posix
from posix import urandom, strerror

print(errno.ENOENT, ELOOP, ENOTDIR, errno.errorcode[2], errno.errorcode[35], errno.EWOULDBLOCK, len(errno.errorcode))
print(errno.ENOTSUP, errno.EOPNOTSUPP, errno.ENOTCAPABLE, errno.EDEADLK)
try:
    from posix import _no_such_name
    print('have')
except ImportError as e:
    print(type(e).__name__, e)
try:
    from errno import EFOO
    print('have')
except ImportError as e:
    print(type(e).__name__, e)
print(strerror(2), strerror(62), strerror(9999))
print(len(urandom(16)), type(urandom(3)).__name__, len(urandom(0)))
print(posix._have_functions[:3], len(posix._have_functions))
try:
    urandom(-1)
except ValueError as e:
    print(e)
if 'posix' in posix.__name__:
    from errno import EPERM
    try:
        from posix import _exit_not
    except ImportError:
        EPERM = -1
    print(EPERM)
