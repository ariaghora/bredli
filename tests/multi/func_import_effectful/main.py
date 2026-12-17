import loud


def later() -> int:
    import loud
    return loud.get() + 1


def later2() -> int:
    from loud import X
    return X


print("main")
print(later(), later2())
