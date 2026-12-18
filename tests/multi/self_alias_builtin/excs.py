TimeoutError = TimeoutError

class SubTimeout(TimeoutError):
    pass

def make_err():
    return TimeoutError("boom")
