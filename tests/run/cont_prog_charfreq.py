# character frequencies with a dict (insertion order matters for ties), most common character, unicode text
def freq(s: str) -> dict[str, int]:
    d: dict[str, int] = {}
    for ch in s:
        if ch in d:
            d[ch] += 1
        else:
            d[ch] = 1
    return d


def most_common(d: dict[str, int]) -> str:
    best = ""
    best_n = 0
    for k in d:
        if d[k] > best_n:
            best = k
            best_n = d[k]
    return best


texts: list[str] = ["mississippi", "abracadabra", "héllo wörld 😀😀", ""]
for t in texts:
    f = freq(t)
    print(f)
    print(len(f), repr(most_common(f)))
f2 = freq("banana")
for k in f2:
    print(k * f2[k])
print([f2[k] for k in f2], list(f2.keys()), list(f2.items()))
