# The import of a fails because b cannot read X from a yet. CPython removes a and b from sys.modules, so the second import runs both bodies again and fails
# the same way; canopy undoes the started flags of the module bodies that raised.
def go() -> None:
    import a


for i in range(2):
    try:
        go()
    except ImportError as e:
        print("ImportError", i)
print("done")
