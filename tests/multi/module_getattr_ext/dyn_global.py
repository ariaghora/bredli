# Module with __getattr__ assigned as a global (not a static def).
def _impl(name):
    if name == "MAGIC":
        return 777
    raise AttributeError(name)

__getattr__ = _impl
