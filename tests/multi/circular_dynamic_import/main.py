# p and q import each other and the first import is inside a function, so both bodies run when go() runs. What q reads of p depends on what p has bound by
# then: P_EARLY is bound, P_LATE is not (hasattr says so, getattr gives its default, p.P_LATE and `from p import P_LATE` raise).
def go() -> int:
    import p
    return p.P_LATE


print(go())
print(go())


def again() -> int:
    import q
    return q.read_late() + q.Q_VALUE


print(again())
