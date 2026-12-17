# An exception caught, handled and re-raised.
def risky(n: int) -> int:
    try:
        return 10 // n
    except ZeroDivisionError:
        print("cleanup")
        raise
    finally:
        print("finally", n)


print(risky(5))
print(risky(0))
