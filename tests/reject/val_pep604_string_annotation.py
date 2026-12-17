# expect-error: string annotations are not supported
def show(x: "int | str") -> str:
    return str(x)


print(show(1))
