# sorted: a new list, key= and reverse=, stability (also with reverse=True), many element types, eager consumers
words: list[str] = ["pear", "fig", "apple", "kiwi", "date", "plum", "Fig", "éclair"]
print(sorted(words), sorted(words, reverse=True))
print(sorted(words, key=len), sorted(words, key=len, reverse=True))
print(sorted(words, key=lambda w: w[-1]), sorted(words, key=lambda w: (len(w), w)))
print(sorted(words, key=str), sorted(words, key=repr), sorted(words, key=None))
print(words)
nums: list[int] = [5, -3, 9, 0, -3, 7, 2]
print(sorted(nums), sorted(nums, reverse=True), sorted(nums, key=abs), sorted(nums, key=lambda v: -v))
print(sorted([2.5, -1.0, 3, True, 0.5]), sorted([1, 2.0, 1.0, True, 1], reverse=True))
print(sorted("hello wörld"), sorted((3, 1, 2)), sorted({3: "c", 1: "a", 2: "b"}), sorted(range(5, 0, -2)))
print(sorted([[2, 1], [1, 5], [1, 2], []]), sorted([(2, "b"), (1, "z"), (2, "a")], reverse=True))
print(sorted([True, False, True]), sorted([[3], [1, 2]], key=len), sorted(["b", "a"], key=lambda c: c == "a"))
print(sorted(x * x for x in nums), sorted(len(w) for w in words), sorted([]))
# stable on a long list with many equal keys (more than one run)
data: list[tuple[int, int]] = []
for i in range(200):
    data.append((i * 7919 % 13, i))
s = sorted(data, key=lambda t: t[0])
print(s[:12], s[-6:])
r = sorted(data, key=lambda t: t[0], reverse=True)
print(r[:12], r[-6:])
print(sorted(data)[:5], sorted(data, reverse=True)[:5], len(data))
print(sorted(sorted(words, key=len), key=lambda w: w[0]))
print(sum(sorted(nums)), min(sorted(nums)), max(sorted(nums, key=abs)), list(sorted(nums)), tuple(sorted(nums)))
for v in sorted(nums, reverse=True):
    print(v, end=" ")
print()
print([w for w in sorted(words, key=len) if len(w) > 3])
