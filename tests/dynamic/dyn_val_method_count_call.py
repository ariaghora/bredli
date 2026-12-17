# were tests/reject/val_method_on_value.py and tests/reject/bm_no_user_name_count_call.py: count called through a value of unknown type
# (no class of the program has a method of that name; the runtime dispatches by the tag of the value)
values = [[1, 1], 'a']
print(values[0].count(1))
vs = [[1, 2, 1], 'abca', (1, 1), 'xx']
print(vs[0].count(1))
for v in vs:
    print(v.count('a' if v == 'abca' else 1))
