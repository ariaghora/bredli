# a module body with effects runs at the first import that executes, inside a function, once
print("start")


def late() -> int:
    import loud
    return loud.get() + 1


print(late())
print(late())
import loud
print("end", loud.X)
