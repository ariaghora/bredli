# try / except / else / finally: control flow, handler selection, return / break / continue through finally
def f(n: int) -> int:
    try:
        return 10 // n
    except ZeroDivisionError as e:
        print("caught", e, repr(e), e.args)
        return -1
    finally:
        print("fin", n)


def g(n: int) -> str:
    try:
        if n == 0:
            raise ValueError("zero")
        if n == 1:
            raise KeyError("one")
        if n == 2:
            return "returned"
    except (KeyError, IndexError) as e:
        return "key:" + str(e)
    except ValueError:
        return "value"
    else:
        print("else", n)
    finally:
        print("finally", n)
    return "end"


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


def nested() -> None:
    try:
        try:
            raise KeyError("a")
        finally:
            print("inner finally")
    except KeyError as e:
        print("outer caught", e)
    try:
        try:
            raise ValueError("v")
        except KeyError:
            print("wrong handler")
    except ValueError as e:
        print("propagated", e)


def finally_wins() -> int:
    try:
        return 1
    finally:
        return 2


print(f(2))
print(f(0))
for k in range(4):
    print(g(k))
print(loop())
nested()
print(finally_wins())
x = [1, 2, 3]
try:
    print(x[5])
except IndexError as e:
    print("idx", e)
except (KeyError, ValueError):
    print("no")
else:
    print("else")
d: dict[str, int] = {}
try:
    d["a"]
except KeyError as e:
    print(e, repr(e), e.args)
try:
    raise ValueError("boom")
except Exception as e:
    print("E", e)
while True:
    try:
        break
    finally:
        print("break through finally")
print("done")
