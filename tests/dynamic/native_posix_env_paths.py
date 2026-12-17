import posix
from posix import putenv, unsetenv, environ

print(type(posix.environ).__name__, type(list(posix.environ)[0]).__name__, type(list(posix.environ.values())[0]).__name__)
print(len(list(posix.environ)) == len(list(posix._create_environ())))
print(posix._create_environ().get(b'PATH') == posix.environ.get(b'PATH'))
print(putenv('CANOPY_POSIX_T1', 'v=1'))
print(posix._create_environ().get(b'CANOPY_POSIX_T1'))
print(b'CANOPY_POSIX_T1' in posix.environ)
print(unsetenv('CANOPY_POSIX_T1'))
print(b'CANOPY_POSIX_T1' in posix._create_environ())
print(posix.putenv(b'CANOPY_POSIX_T2', b'2'), posix._create_environ().get(b'CANOPY_POSIX_T2'))
posix.unsetenv(b'CANOPY_POSIX_T2')

cases = ['', '/', '//', '///', '//a', '///a', '/a/../b', 'a//b/./c/..', '/..', 'a/..', '..', 'a/../../b',
         '/a/../../b', '//..', '//a/..', '//a/../b', '///..', '/a//', 'a/', './a', './', '../a', '...', 'a/.../..']
for c in cases:
    print(repr(c), repr(posix._path_normpath(c)), repr(posix._path_splitroot_ex(c)))
for c in [b'', b'/', b'//', b'///a', b'a/../b', b'//../a']:
    print(repr(c), repr(posix._path_normpath(c)), repr(posix._path_splitroot_ex(c)))

for bad in [1, None, 2.5]:
    try:
        posix._path_normpath(bad)
    except TypeError as e:
        print('np err', e)
for bad in [1, None]:
    try:
        posix._path_splitroot_ex(bad)
    except TypeError as e:
        print('sr err', e)
try:
    posix.putenv('a=b', 'x')
except ValueError as e:
    print('put eq', e)
try:
    posix.putenv('a\x00b', 'x')
except ValueError as e:
    print('put nul', e)
try:
    posix.unsetenv()
except TypeError as e:
    print('unset', e)
try:
    posix.putenv('a')
except TypeError as e:
    print('put1', e)
print(type(environ).__name__, environ.get(b'PATH') == posix.environ.get(b'PATH'))
print(posix._path_normpath('x/../y'), posix._path_splitroot_ex('/z'), len(posix._have_functions))
print(posix.cpu_count(), type(posix.cpu_count()).__name__)
try:
    posix.cpu_count(1)
except TypeError as e:
    print('cpu err', e)
print(putenv('CANOPY_POSIX_T3', '3'))
unsetenv('CANOPY_POSIX_T3')
from posix import _path_normpath, _path_splitroot_ex, _create_environ
print(_path_normpath('a/b/../c'), _path_splitroot_ex('//q/r'), type(_create_environ()).__name__)
