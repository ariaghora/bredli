# expect-error: the class 'K' cannot be replaced through globals()
class K:
    pass

globals()['K'] = 5
