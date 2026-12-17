# a name the partly run module has not defined yet: CPython's ImportError text (the path in it is this machine's)
def show(header: str, e: Exception) -> None:
    t = str(e)
    print(header, type(e).__name__, t.split(" (")[0], "consider renaming" in t, t.endswith("if it has the same name as a library you intended to import)"))
    # CPython shows the module file as an absolute path
    if "consider renaming '" in t:
        shown = t.split("consider renaming '")[1].split("'")[0]
    else:
        shown = t.rsplit("(", 1)[1].rstrip(")")
    print("  absolute path:", shown.startswith("/"), "ends with .py:", shown.endswith(".py"))


try:
    import a
except ImportError as e:
    show("cycle", e)
try:
    import pkg
except ImportError as e:
    show("package", e)
print("done")
