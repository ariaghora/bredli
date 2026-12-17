# globals()['__doc__'] is the module docstring: since CPython 3.13 the indentation common to the lines after the first is removed
"""   Title line.

    Body line one.
      Body line two (more indented).

    Last body line.
    """


def doc_in_function():
    return globals()["__doc__"]


print(repr(globals()["__doc__"]))
print(doc_in_function() == globals()["__doc__"])
print(globals()["__name__"], globals()["__package__"], globals()["__spec__"])
try:
    print(globals()["__cached__"])
except KeyError as e:
    print("KeyError", e)
