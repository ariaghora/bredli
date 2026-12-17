import sys

try:
    import fast_impl_missing as impl
except ImportError:
    import slow_impl as impl
print(impl.name())

try:
    from missing_two import thing
except ImportError:
    thing = 5
print(thing)

if len(sys.argv) > 0:
    import loud
    print(loud.X)

try:
    import quiet
except ImportError:
    print("never")
else:
    print("else", quiet.X)
finally:
    print("finally")
