nums = [1, 2.5, True, 0, -1.5]
for a in nums:
    print([a < b for b in nums], [a == b for b in nums], [a >= b for b in nums])
strs = ['a', 'ab', 'b', '']
for a in strs:
    print([a < b for b in strs], [a == b for b in strs], [a != b for b in strs])
lists = [[1, 2], [1, 3], [1], []]
for a in lists:
    print([a < b for b in lists], [a == b for b in lists])
tuples = [(1, 2), (1, 3), (1,), ()]
for a in tuples:
    print([a <= b for b in tuples], [a != b for b in tuples])
odd = [None, 0, 'a', 1, [1], (1,)]
print(odd[0] == odd[0], odd[0] != odd[1], odd[4] == odd[4], odd[2] == odd[3], odd[4] == odd[5], odd[3] == odd[3])
