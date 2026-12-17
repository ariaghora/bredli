# was a reject test (F7: a module that does not exist is an ImportError at run time, as in CPython)
try:
    import nomodule_m4
except ModuleNotFoundError as e:
    print(e)
print(1)
