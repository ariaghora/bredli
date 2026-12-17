# expect-error: cannot be assigned through globals()
globals()["__name__"] = "other"
print(globals()["__name__"])
