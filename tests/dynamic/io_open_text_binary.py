import os

p = 'canopy_io_text_test.txt'
pb = 'canopy_io_bin_test.bin'
px = 'canopy_io_excl_test.txt'

# Text write + print(file=..., flush=...) + read + iteration
with open(p, 'w', encoding='utf-8') as f:
    print('alpha', 1, sep=':', file=f, flush=True)
    f.write('beta\n')
    f.writelines(['gamma\n', 'delta\n'])
    print('mode:', f.mode, 'enc:', f.encoding, 'err:', f.errors, 'rw:', f.readable(), f.writable(), f.seekable(), 'closed:', f.closed)
print('after with closed:', f.closed)

with open(p, 'r', encoding='utf-8') as f:
    print('lines:', [line for line in f])
    f.seek(0)
    print('read5:', repr(f.read(5)), 'tell:', f.tell())
    print('readline:', repr(f.readline()))
    print('readlines:', f.readlines())

# Append mode
with open(p, 'a', encoding='utf-8') as f:
    f.write('epsilon\n')
with open(p, 'r', encoding='utf-8') as f:
    print('after append:', f.readlines()[-1])

# Read/write + truncate
with open(p, 'r+', encoding='utf-8') as f:
    first = f.readline()
    f.truncate(len(first))
with open(p, 'r', encoding='utf-8') as f:
    print('after truncate:', repr(f.read()))

# Encodings and newline translation
with open(pb, 'wb') as f:
    f.write(b'one\r\ntwo\rthree\n')
with open(pb, 'r', encoding='utf-8', newline=None) as f:
    print('universal:', repr(f.read()), 'nl:', f.newlines)
with open(pb, 'r', encoding='utf-8', newline='') as f:
    print('keep nl:', f.readlines())

# UTF-8-SIG and latin-1
with open(pb, 'w', encoding='utf-8-sig') as f:
    f.write('caf\xe9')
with open(pb, 'rb') as f:
    print('sig raw:', f.read())
with open(pb, 'r', encoding='utf-8-sig') as f:
    print('sig read:', f.read())

with open(pb, 'w', encoding='latin-1') as f:
    f.write('caf\xe9')
with open(pb, 'rb') as f:
    print('latin1 raw:', f.read())

# Binary read/write/seek/tell and unbuffered FileIO
with open(pb, 'wb') as f:
    n = f.write(b'0123456789')
    print('wrote:', n)
with open(pb, 'rb', buffering=0) as f:
    print('unbuf:', f.read(4), f.tell(), f.seek(-2, 2), f.read())

# Exclusive creation 'x' and FileExistsError
with open(px, 'x', encoding='utf-8') as f:
    f.write('fresh')
try:
    open(px, 'x')
    print('ERROR: should fail')
except FileExistsError:
    print('FileExistsError ok')

os.remove(p)
os.remove(pb)
os.remove(px)
