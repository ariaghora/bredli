# The first import of a is inside a function, so the bodies of a and b run when go() runs. b reads a name of a that a has not bound yet when it asks:
# python3 raises ImportError there (catchable), and canopy raises it at run time too.
def go() -> None:
    import a


try:
    go()
except ImportError as e:
    text = str(e)
    print("ImportError", text[:text.index(" (")], "consider renaming" in text)
print("done")
