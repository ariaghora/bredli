# del d[k] and del xs[i] (positive and negative index), several targets in one statement, deleting in loops
d: dict[str, int] = {"a": 1, "b": 2, "c": 3, "d": 4}
del d["b"]
print(d)
del d["a"], d["d"]
print(d, len(d))
xs: list[int] = [10, 20, 30, 40, 50, 60]
del xs[0]
del xs[-1]
print(xs)
del xs[1], xs[1]
print(xs, len(xs))
i = 0
nums: list[int] = [1, 2, 3, 4, 5, 6, 7, 8]
while i < len(nums):
    if nums[i] % 2 == 0:
        del nums[i]
    else:
        i += 1
print(nums)
for k in range(5):
    d[str(k)] = k
for key in ["0", "2", "4"]:
    del d[key]
print(d)
del xs[0]
del xs[0]
print(xs, not xs)
