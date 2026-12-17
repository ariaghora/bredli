# sys.argv[1:] is an empty list when no arguments are given; slices past the end are empty too
import sys

rest = sys.argv[1:]
print(rest)
print(len(rest))
for a in rest:
    print("never", a)
print(len(sys.argv[1:]), len(sys.argv[2:]), len(sys.argv[1:5]), len(sys.argv[99:]))
print(sys.argv[1:][::-1])
print(sys.argv[1:] + ["tail"])
print(sys.argv[1:] == [])
