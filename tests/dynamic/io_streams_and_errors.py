import gc
import io
import os
import sys

# io module exports & ABC hierarchy
print('bufsize:', io.DEFAULT_BUFFER_SIZE, 'text_enc:', io.text_encoding(None))
print('abc:', issubclass(io.FileIO, io.RawIOBase), issubclass(io.BufferedReader, io.BufferedIOBase),
      issubclass(io.BytesIO, io.BufferedIOBase), issubclass(io.TextIOWrapper, io.TextIOBase),
      issubclass(io.StringIO, io.TextIOBase))
print('unsup mro:', issubclass(io.UnsupportedOperation, OSError), issubclass(io.UnsupportedOperation, ValueError))

# StringIO + print(file=...) including 0-arg print(file=...)
s = io.StringIO()
print('hello', 'world', sep='-', file=s)
print(file=s)
print('caf\xe9', end='!', file=s, flush=True)
print('sio val:', repr(s.getvalue()), 'tell:', s.tell())
s.seek(0)
print('sio lines:', s.readlines())
s.seek(3)
s.truncate()
print('sio trunc:', repr(s.getvalue()))

s2 = io.StringIO('a\r\nb\rc\n', newline=None)
print('sio nl:', repr(s2.getvalue()), s2.newlines)

# BytesIO
b = io.BytesIO(b'abcdef')
print('bio:', b.read(2), b.tell(), b.seek(0, 2), b.write(b'XY'), b.getvalue())
ba = bytearray(3)
b.seek(1)
got = b.readinto(ba)
print('readinto:', got, bytes(ba))
b.seek(10)
b.write(b'Z')
print('sparse:', b.getvalue())

# sys.stdin / stdout / stderr attributes & writes
print('std:', sys.stdin.name, sys.stdin.mode, sys.stdout.name, sys.stdout.mode, sys.stderr.name, sys.stderr.mode)
print('stdout_direct', file=sys.stdout)
sys.stdout.write('via_write\n')
sys.stdout.flush()

# Interleaved print(), sys.stdout.write(), writelines(), print(file=sys.stdout), and sys.stdout.buffer.write()
print('P1', end='-')
sys.stdout.write('W1-')
print('P2')
sys.stdout.write('A')
sys.stdout.writelines(['B', 'C'])
print('D', end='')
print('E', file=sys.stdout, end='')
print('F', flush=True)
print('H', end='-')
sys.stdout.flush()
sys.stdout.buffer.write(b'I-')
print('J')
print('K', end='-')
sys.stdout.flush()
sys.stdout.buffer.write(b'L-')
sys.stdout.buffer.flush()
print('M')

# Exact error types
try:
    open('no_such_canopy_file_999.txt')
except FileNotFoundError:
    print('FileNotFoundError ok')

try:
    open('.', 'r')
except IsADirectoryError:
    print('IsADirectoryError ok')

for bad_mode in ['z', 'rw', 'bt', 'rr']:
    try:
        open('unused.txt', bad_mode)
    except ValueError:
        print('bad_mode ok:', bad_mode)

try:
    open('unused.txt', 'rb', encoding='utf-8')
except ValueError:
    print('bin_enc ok')

s.close()
try:
    s.read()
except ValueError:
    print('closed StringIO ok')

b.close()
try:
    b.getvalue()
except ValueError:
    print('closed BytesIO ok')

try:
    io.BytesIO().fileno()
except io.UnsupportedOperation:
    print('UnsupportedOperation fileno ok')

# GC finalization of unclosed file flushes buffered writes to disk
pgc = 'canopy_io_gc_test.txt'
def leak_file(path):
    f = open(path, 'w', encoding='utf-8')
    f.write('flushed_by_gc')
leak_fn = leak_file
leak_fn(pgc)
gc.collect()
with open(pgc, 'r', encoding='utf-8') as f:
    print('gc flushed:', f.read())
os.remove(pgc)
