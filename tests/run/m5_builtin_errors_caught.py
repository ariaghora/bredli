# Built-in errors caught by class: their classes and messages.
def probe(kind: int) -> str:
    xs = [1, 2, 3]
    d = {"a": 1}
    try:
        if kind == 0:
            return str(xs[10])
        if kind == 1:
            return str(d["zz"])
        if kind == 2:
            return str(1 // (kind - 2))
        if kind == 3:
            return str(int("x1"))
        return "ok"
    except (IndexError, KeyError) as e:
        return type(e).__name__ + ": " + str(e)
    except ArithmeticError as e:
        return "arith " + str(e)
    except Exception as e:
        return "other " + type(e).__name__ + " " + str(e)


for k in range(5):
    print(k, probe(k))
