# expect-exit: 1
# expect-stdout: cleanup
# expect-stdout: finally 0
# expect-stderr: ZeroDivisionError: division by zero
def risky(n: int) -> int:
    try:
        return 10 // n
    except ZeroDivisionError:
        print("cleanup")
        raise
    finally:
        print("finally", n)


print(risky(0))
