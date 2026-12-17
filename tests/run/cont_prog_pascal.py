# Pascal's triangle with lists, row sums, and a palindrome check with slices
def next_row(row: list[int]) -> list[int]:
    out: list[int] = [1]
    for i in range(len(row) - 1):
        out.append(row[i] + row[i + 1])
    out.append(1)
    return out


tri: list[list[int]] = [[1]]
for _ in range(9):
    tri.append(next_row(tri[-1]))
for r in tri:
    print(r, sum(r))
print(tri[-1][::2], tri[5][1:-1], len(tri))


def is_pal(s: str) -> bool:
    cleaned = ""
    for ch in s.lower():
        if "a" <= ch <= "z":
            cleaned += ch
    return cleaned == cleaned[::-1]


for w in ["Racecar", "A man, a plan, a canal: Panama", "hello", "", "Was it a car or a cat I saw?"]:
    print(repr(w), is_pal(w))
