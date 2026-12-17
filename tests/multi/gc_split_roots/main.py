import mod_a
import mod_b

# Heavy GC churn in main module while mod_a and mod_b globals/defaults/classes are only rooted in their own modules.
acc = 0
for i in range(2000):
    tmp_list = [j for j in range(400)]
    tmp_str = "churn_" * 60
    acc += tmp_list[-1] + len(tmp_str)

print(acc)
print(len(mod_a.G_LIST), mod_a.G_LIST[199])
print(mod_a.G_DICT["key_49"], mod_a.G_BIG.bit_length(), mod_a.G_STR)
print(mod_a.G_CLOSURE("next"))
print(mod_b.with_defaults(2))
print(mod_b.G_REG.describe())
