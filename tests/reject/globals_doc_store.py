# expect-error: assigning the module docstring through globals() is not supported
globals()["__doc__"] = "text"
print(globals()["__doc__"])
