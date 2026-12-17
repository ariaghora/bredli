# A parameter default that is not a constant (a tuple) in an imported module: its hidden variable carries the module prefix.
import helper

print(helper.pick(1))
print(helper.pick(1, (4, 5)))
print(helper.names())
print(helper.names(extra=["a"]))
