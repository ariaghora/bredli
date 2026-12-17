# type reaches a value and is called with three arguments (was tests/reject/type_value_three_args.py)
class A:
    pass


T = [type(A), 1][0]
N = T("N", (), {})
print(N.__name__)
