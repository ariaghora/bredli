# was tests/reject/val_set_mixed.py: a set of mixed element types
values = {1, 'a', 2.5}
print(len(values))
print(1 in values, 'a' in values, 2.5 in values)
