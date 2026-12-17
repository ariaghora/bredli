# matrix multiplication, transpose and identity with lists of lists and comprehensions
def matmul(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    n = len(a)
    m = len(b[0])
    k = len(b)
    out: list[list[int]] = []
    for i in range(n):
        row: list[int] = []
        for j in range(m):
            s = 0
            for t in range(k):
                s += a[i][t] * b[t][j]
            row.append(s)
        out.append(row)
    return out


def transpose(a: list[list[int]]) -> list[list[int]]:
    return [[a[i][j] for i in range(len(a))] for j in range(len(a[0]))]


def identity(n: int) -> list[list[int]]:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


m1: list[list[int]] = [[1, 2, 3], [4, 5, 6]]
m2: list[list[int]] = [[7, 8], [9, 10], [11, 12]]
print(matmul(m1, m2))
print(transpose(m1), transpose(transpose(m1)) == m1)
print(identity(3), matmul(identity(2), m1) == m1)
p: list[list[int]] = identity(2)
for _ in range(10):
    p = matmul(p, [[1, 1], [1, 0]])
print(p, p[0][1])
for row in m2:
    print(row, sum(row), row[::-1])
