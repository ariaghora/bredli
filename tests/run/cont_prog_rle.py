# run-length encoding of a string into a list of (char, count) tuples, and decoding it again
def encode(s: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append((s[i], j - i))
        i = j
    return out


def decode(pairs: list[tuple[str, int]]) -> str:
    out = ""
    for p in pairs:
        out += p[0] * p[1]
    return out


for text in ["aaabccdddd", "", "x", "日日本本本😀😀", "abc"]:
    enc = encode(text)
    print(enc, len(enc), decode(enc) == text)
