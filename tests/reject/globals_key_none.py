# expect-error: globals() keys must be str (got NoneType)
globals()[None] = 2
