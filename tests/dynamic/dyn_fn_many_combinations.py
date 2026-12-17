# 64 argument-type combinations of one two-parameter function (more than the instance limit)
def pair(a, b):
    return str(a) + "|" + str(b)


print(pair(1, 1), pair(1, 2.5), pair(1, True), pair(1, "s"), pair(1, None), pair(1, [1]), pair(1, {1: 2}), pair(1, (1, 2)))
print(pair(2.5, 1), pair(2.5, 2.5), pair(2.5, True), pair(2.5, "s"), pair(2.5, None), pair(2.5, [1]), pair(2.5, {1: 2}), pair(2.5, (1, 2)))
print(pair(True, 1), pair(True, 2.5), pair(True, True), pair(True, "s"), pair(True, None), pair(True, [1]), pair(True, {1: 2}), pair(True, (1, 2)))
print(pair("s", 1), pair("s", 2.5), pair("s", True), pair("s", "s"), pair("s", None), pair("s", [1]), pair("s", {1: 2}), pair("s", (1, 2)))
print(pair(None, 1), pair(None, 2.5), pair(None, True), pair(None, "s"), pair(None, None), pair(None, [1]), pair(None, {1: 2}), pair(None, (1, 2)))
print(pair([1], 1), pair([1], 2.5), pair([1], True), pair([1], "s"), pair([1], None), pair([1], [1]), pair([1], {1: 2}), pair([1], (1, 2)))
print(pair({1: 2}, 1), pair({1: 2}, 2.5), pair({1: 2}, True), pair({1: 2}, "s"), pair({1: 2}, None), pair({1: 2}, [1]), pair({1: 2}, {1: 2}), pair({1: 2}, (1, 2)))
print(pair((1, 2), 1), pair((1, 2), 2.5), pair((1, 2), True), pair((1, 2), "s"), pair((1, 2), None), pair((1, 2), [1]), pair((1, 2), {1: 2}), pair((1, 2), (1, 2)))
