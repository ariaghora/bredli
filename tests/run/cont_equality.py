# deep equality and ordering of lists, tuples, strs and numbers; a list never equals a tuple; 1 == 1.0 == True
print([1, 2] == [1, 2], [1, 2] == [2, 1], [[1], [2]] == [[1], [2]], [1, [2, 3]] == [1, [2, 4]])
print([1, 2] != [1, 2], [1] != [2])
print([1, 2.0, True] == [1.0, 2, 1], (1, 2) == (1.0, 2.0), 1 == 1.0, 1.0 == True)
print([1, 2] < [1, 3], [1, 2] < [1, 2, 0], [2] > [1, 9, 9], [1, 2] <= [1, 2], [3] >= [3, 0])
print((1, "a") < (1, "b"), (2,) > (1, 99), ("a", 1) <= ("a", 1))
print("abc" < "abd", "a" < "ab", "B" < "a", "é" > "z", "日" > "z")
d1: dict[str, int] = {"a": 1, "b": 2}
d2: dict[str, int] = {"b": 2, "a": 1}
print(d1 == d2, d1 != d2, d1 == {"a": 1}, d1 == {"a": 1, "b": 3})
pair = [[1, 2], (1, 2)]
print(pair[0] == pair[1], pair[0] == [1, 2], pair[1] == (1, 2), pair[0] != pair[1])
empty: list[int] = []
print(empty == [], empty < [0], [()] == [()], [(1,)] < [(2,)])
