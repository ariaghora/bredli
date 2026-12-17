x = 10
def getx() -> int:
    return x
def set_bump(v: int) -> None:
    global_marker = v
    print("bump arg", global_marker)
x = x + 0
