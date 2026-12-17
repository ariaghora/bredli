class Low(Exception):
    pass


class High(Exception):
    pass


def lower(n):
    if n == 0:
        raise Low("zero")
    return 10 // n


def upper(n):
    try:
        return lower(n)
    except Low as e:
        raise High("high") from e


try:
    upper(0)
except High as e:
    print(e, type(e.__cause__).__name__, e.__cause__, e.__suppress_context__)
    print(type(e.__context__).__name__)

try:
    try:
        1 // 0
    except ZeroDivisionError:
        raise KeyError("k")
except KeyError as e:
    print(repr(e), type(e.__context__).__name__, e.__cause__, e.__suppress_context__)

try:
    try:
        {}["a"]
    except KeyError:
        raise ValueError("v") from None
except ValueError as e:
    print(e.__cause__, e.__suppress_context__, type(e.__context__).__name__)

results = []
for i in range(4):
    try:
        results.append(upper(i))
    except High:
        results.append(-1)
    finally:
        results.append(100 + i)
print(results)


def safe(v: str):
    try:
        return {"1": 1, "7": 7}[v]
    except (ValueError, KeyError):
        return None


print([safe(v) for v in ["1", "x", "7"]])
print(issubclass(KeyError, LookupError), issubclass(ZeroDivisionError, ArithmeticError), issubclass(High, Exception))
