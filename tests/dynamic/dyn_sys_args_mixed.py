# values taken from sys.argv mixed with other types in one list and one variable
# args: 7 seven
import sys

items = sys.argv[1:]
items.append(len(items))
items.append(None)
print(items)
cur = len(sys.argv[1])
cur = cur + 1
cur = str(cur) + sys.argv[2]
print(cur)
print(len(sys.argv) % 2 == 1, sys.argv[2][0:2])
