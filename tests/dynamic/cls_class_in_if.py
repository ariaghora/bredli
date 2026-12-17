import sys

if len(sys.argv) > 99:
    class Maybe:
        name = "first"
else:
    class Maybe:
        name = "second"

print(Maybe.name, Maybe().name)

if True:
    class Only:
        def hi(self):
            return "hi"

print(Only().hi())

try:
    class Guarded:
        value = 7
except ImportError:
    class Guarded:
        value = 8

print(Guarded.value)
