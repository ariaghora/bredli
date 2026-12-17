# Comparisons involving bool and int, plus logical results
print(True == 1, False == 0, True == 1 + 1, True != 1, False != 0)
print(False < True, True < False, True > False, True <= True, False >= True)
print(True == 1.0, False == 0.0, True < 1.5, False > -0.5)
print(True > 0, True < 2, False < -1, True == True, False == False, True != False)
print(1 < True + 1 < 3, False < True < 2)
print(not True, not False, not 0, not 1, not 2, not -1)
print(True and False, True or False, False or False, True and True)
print(bool(1) == True, bool(0) == False, bool(5) == bool(7))


def is_pos(n: int) -> bool:
    return n > 0


def both(a: bool, b: bool) -> bool:
    return a and b


print(is_pos(3), is_pos(0), is_pos(-3), both(is_pos(1), is_pos(2)), both(is_pos(1), is_pos(-2)))
print(is_pos(5) == True, is_pos(-5) == False, is_pos(5) == is_pos(1), is_pos(5) != is_pos(-1))
print(is_pos(3) + is_pos(2) + is_pos(-1))
