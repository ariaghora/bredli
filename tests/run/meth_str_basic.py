# methods of a receiver whose static type is str. The first five blocks are the former reject tests cont_str_method_join / split /
# replace / startswith / strip (tests/reject, moved here), unchanged.
xs = ["a", "b"]
print(",".join(xs))
s = "a b c"
print(s.split())
r = "abc"
print(r.replace("a", "b"))
q = "abc"
print(q.startswith("a"))
p = "  x  "
print(p.strip())


def words(text: str) -> list[str]:
    return text.split()


def vowels(text: str) -> int:
    n: int = 0
    for ch in text.lower():
        if "aeiou".find(ch) >= 0:
            n += 1
    return n


def shout(text: str) -> str:
    return text.strip().upper().replace(" ", "_") + "!"


w: list[str] = words("  the quick  brown fox ")
print(w, len(w), vowels("Education"), shout("  hello world "))

t: str = "one two  three"
print(t.split(), t.split(" "), t.split(None, 1), t.split(maxsplit=1), t.split(" ", 2), t.split(sep=","))
print(t.rsplit(), t.rsplit(" ", 1), t.rsplit(None, 1), t.rsplit(maxsplit=1), t.rsplit(sep="o"))
print("a,b,,c".split(","), ",".split(","), "".split(","), "".split(), "  ".split(), "a b c".split())
print("a\nb\r\nc\rd".splitlines(), "a\nb\r\n".splitlines(True), "a\nb\n".splitlines(keepends=True), "".splitlines(), "\n".splitlines())
print("-".join(["x", "y", "z"]), "".join(["x", "y"]), "-".join([]), "ab".join("123"), ", ".join(("p", "q")))
print("  pad ".strip(), "  pad ".lstrip(), "  pad ".rstrip(), "xxpadxx".strip("x"), "xxpadxx".lstrip("x"), "xxpadxx".rstrip("x"), "abcba".strip("ab"))
print("aXbXc".replace("X", "-"), "aXbXc".replace("X", "-", 1), "aXbXc".replace("X", "-", 0), "abc".replace("", "-"), "abc".replace("", "-", 2), "".replace("", "z"))
print("hello".startswith("he"), "hello".startswith(("x", "he")), "hello".startswith("lo", 3), "hello".endswith("lo"), "hello".endswith(("x", "lo")), "hello".endswith("el", 0, 3))
print("hello".find("l"), "hello".rfind("l"), "hello".find("z"), "hello".find("l", 3), "hello".find("l", -2), "hello".find("", 5), "hello".find("", 6), "hello".rfind("l", 0, 3))
print("hello".index("e"), "hello".rindex("l"), "hello".count("l"), "hello".count("l", 3), "hello".count(""), "aaaa".count("aa"), "hello".count("z"))
print("a-b-c".partition("-"), "a-b-c".rpartition("-"), "abc".partition("-"), "abc".rpartition("-"), "a--b".partition("--"))
print("ab".ljust(5, "*"), "ab".rjust(5, "*"), "ab".center(6, "*"), "abc".center(6, "*"), "ab".ljust(1), "ab".center(5), "7".zfill(3), "-7".zfill(4), "+7".zfill(4), "abc".zfill(2))
print("a\tb".expandtabs(), "a\tb".expandtabs(4), "ab\tc".expandtabs(tabsize=2), "ab".removeprefix("a"), "ab".removesuffix("b"), "ab".removeprefix("x"))
print("abc".isascii(), "é".isascii(), "  \t".isspace(), "".isspace(), " x".isspace())

u: str = "héllo wörld 世界"
print(u.split(), u.find("w"), u.index("ö"), u.count("l"), u.replace("ö", "o"), u.partition(" "), u.rfind("界"), u.center(20, "*"))
print(u.startswith("hé"), u.endswith("界"), u.strip("h界"), u.ljust(15, "."), u[1:4].zfill(5))

n: int = u.find("w")
m = t.count(" ") + t.find("t")
flag: bool = t.startswith("one") and not t.endswith("x")
first: str = t.split()[0]
print(n, m, flag, first, len(t.split()), t.split()[-1].upper())

# the elements of a list are values of unknown type: the same methods work on them
text = "the rain in spain"
freq: dict[str, int] = {}
for word in text.split():
    freq[word] = freq.get(word, 0) + 1
print(freq)
acc = ""
for part in "a=1;b=2;c=3".split(";"):
    kv = part.partition("=")
    acc += kv[0] + ":" + kv[2] + ","
print(acc.rstrip(","))
lines = "  alpha \n beta\n\n gamma  ".splitlines()
print([ln.strip().title() for ln in lines if ln.strip()], lines[0].strip().isalpha(), lines[1].lstrip().capitalize())
