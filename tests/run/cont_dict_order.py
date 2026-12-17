# dicts keep insertion order; delete and reinsert moves a key to the end; updating a key keeps its place
d: dict[str, int] = {}
for w in ["pear", "apple", "fig", "kiwi", "plum"]:
    d[w] = len(w)
print(d)
del d["apple"]
print(d)
d["apple"] = 0
print(d)
d["pear"] = 99
print(d)
del d["pear"]
del d["plum"]
d["plum"] = 1
d["pear"] = 2
print(d)
for k in d:
    print(k, d[k])
nums: dict[int, str] = {}
for i in [5, 3, 9, 1, 3, 5, 7]:
    nums[i] = str(i * i)
print(nums)
for i in range(20):
    nums[i * 2 + 1] = "o"
    if i % 3 == 0 and (i * 2 + 1) in nums:
        del nums[i * 2 + 1]
print(nums, len(nums))
