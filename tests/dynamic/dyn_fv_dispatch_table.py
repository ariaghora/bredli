# a command interpreter with a table of named functions and lambdas
def push(stack, x):
    stack.append(x)
    return stack


def size(stack, x):
    return len(stack)


commands = {"push": push, "size": size, "echo": lambda s, x: x}
stack = []
for cmd in [["push", 1], ["push", "two"], ["size", 0], ["echo", 3.5], ["nope", 0]]:
    name = cmd[0]
    arg = cmd[1]
    if name in commands:
        print(name, commands[name](stack, arg))
    else:
        print(name, "unknown")
