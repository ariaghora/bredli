# bubble sort, insertion sort and binary search on lists of ints; sorting strings; reversing with slices
def bubble(xs: list[int]) -> list[int]:
    ys = xs[:]
    n = len(ys)
    for i in range(n):
        for j in range(n - 1 - i):
            if ys[j] > ys[j + 1]:
                tmp = ys[j]
                ys[j] = ys[j + 1]
                ys[j + 1] = tmp
    return ys


def insertion(xs: list[str]) -> list[str]:
    out: list[str] = []
    for x in xs:
        k = len(out)
        out.append(x)
        while k > 0 and out[k - 1] > x:
            out[k] = out[k - 1]
            k -= 1
        out[k] = x
    return out


def bsearch(xs: list[int], target: int) -> int:
    lo = 0
    hi = len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


data: list[int] = [34, 7, 23, 32, 5, 62, 32, -4, 0, 15]
sorted_data = bubble(data)
print(data)
print(sorted_data)
print(sorted_data[::-1])
for t in [23, 62, -4, 100, 1]:
    print(t, bsearch(sorted_data, t))
print(insertion(["pear", "Apple", "fig", "éclair", "apple", "日本", "zebra"]))
print(sorted_data[:3], sorted_data[-3:], sorted_data[3:-3])
