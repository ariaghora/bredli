# a first import inside an if: the module body runs once, at the first import that executes
import sys
if len(sys.argv) > 5:
    import loud
else:
    print("no")
import loud
print(loud.X)
