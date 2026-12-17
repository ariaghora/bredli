# comprehensions, conditions and membership over sys.argv[1:]
# args: 3 1 2
import sys

lens = [len(a) for a in sys.argv[1:]]
print(lens)
print([a * 2 for a in sys.argv[1:]])
print([a for a in sys.argv[1:] if a != "1"])
print("2" in sys.argv[1:], "9" in sys.argv[1:])
print(sys.argv[1:] * 2)
print(sys.argv[1:] + ["z"])
if len(sys.argv) < 2:
    print("usage")
else:
    print("got", len(sys.argv) - 1)
