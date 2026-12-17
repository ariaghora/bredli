# multi-file: top-level code runs once, at first import, in import order
print("main 1")
import a
print("main 2")
import b
import a
print("main 3")
