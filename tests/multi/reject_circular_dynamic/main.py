# expect-error: is in a cycle of imports that includes a module whose body runs at the first import that executes
# python3 runs this and prints nothing; b would be imported inside an if of a, which is in place, so b runs at run time while a, the module it reads, does not.
import a
