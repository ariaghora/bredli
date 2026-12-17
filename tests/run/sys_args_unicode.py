# non-ASCII arguments, an argument with a space and one with a quote: printing, len, repr in a list
# args: héllo 日本語 😀 'with space' "it's"
import sys

print(len(sys.argv))
for a in sys.argv[1:]:
    print(a, len(a))
print(sys.argv[1:])
print(sys.argv[4], sys.argv[5])
print(sys.argv[2][0], sys.argv[3][-1])
