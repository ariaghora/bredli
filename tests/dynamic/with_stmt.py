class Managed:
    def __enter__(self):
        print("enter")
        return 1

    def __exit__(self, exc_type, exc, tb):
        print("exit", exc_type is None)
        return False


with Managed() as f:
    print(f)
