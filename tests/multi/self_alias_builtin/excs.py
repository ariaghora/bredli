TimeoutError = TimeoutError

class CancelledError(BaseException):
    pass

def make_err():
    return TimeoutError("boom")
