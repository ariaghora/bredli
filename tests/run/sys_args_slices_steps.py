# slices of sys.argv with literal lower bounds, upper bounds of both signs and positive literal steps
# args: a b c d e f g
import sys

print(sys.argv[1::2])
print(sys.argv[2::3])
print(sys.argv[1:4:2])
print(sys.argv[1:-1])
print(sys.argv[3:100])
print(sys.argv[2:1])
print(sys.argv[1:0])
print(sys.argv[7:])
print(sys.argv[8:])
print(sys.argv[1:-100])
print(sys.argv[2:-2:2])
print(len(sys.argv[1::3]))
