# item 7 (run-time changes of classes and names): globals replace func
def greet() -> str:
    return 'hi'


def run() -> str:
    return greet()


def new_greet() -> str:
    return 'hello there'


print(run())
name = 'gr' + 'eet'
globals()[name] = new_greet
print(run())
globals()['greet'] = lambda: 'from a lambda'
print(run())
print(greet())
