# _random.Random.seed with a float, bytes and str (CPython hashes a str or bytes with its siphash, a float with its hash)
import _random

r = _random.Random()
r.seed(1.5)
print(r.random())
r.seed(b'xyz')
print(r.random())
r.seed('hello')
print(r.random())
r.seed(bytearray(b'ab')) if False else None
r.seed(2.0)
print(r.random())
r.seed(-0.0)
print(r.random())
r.seed(42)
print(r.random())
try:
    r.seed([1])
except TypeError as e:
    print(e)
