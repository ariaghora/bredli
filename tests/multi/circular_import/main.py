# a circular import: each module runs once, and the other sees the names defined so far
import a

print(a.fa(), a.b.fb())
