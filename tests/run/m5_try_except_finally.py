# try / except / else / finally with returns and raises.
def parse(text: str) -> int:
    try:
        if text == "":
            raise ValueError("empty")
        if text == "zero":
            return 10 // 0
        return len(text)
    except ValueError as e:
        print("value error:", e)
        return -1
    except ZeroDivisionError:
        print("division")
        raise
    else:
        print("else-unreachable")
    finally:
        print("finally", repr(text))


def loop() -> int:
    total = 0
    for i in range(6):
        try:
            if i == 1:
                continue
            if i == 4:
                break
            total += i
        finally:
            total += 100
    return total


print(parse("abc"))
print(parse(""))
try:
    parse("zero")
except ZeroDivisionError as e:
    print("outer", e)
print(loop())
