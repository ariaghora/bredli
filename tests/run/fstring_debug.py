# f-string `=` debug fields: the source text of the field, then the value (repr unless a conversion or a format spec is given)
x: int = 5
f: float = 3.14159
s: str = "hi"
print(f"{x=}")
print(f"{x = }")
print(f"{ x=}")
print(f"{x=   }|{x   =}")
print(f"{x=!s}", f"{x=!r}", f"{s=}", f"{s=!s}", f"{s=!a}", f"{s = !r}")
print(f"{x=:>5}|{f=:.2f}|{f = :8.1f}|{s=:*^8}")
print(f"{x+1=}", f"{x * 2 = }", f"{s + '!'=}", f"{x==5=}", f"{x!=5=}")
print(f"{x=:}|{s=:}")
print(f"{(x, s)=}")
print(f"{x=}" f"{s=}")
print(f"""{
    x
    =}""")
print(f"{x=!s:>6}|{s=!r:>8}")
print(f"{'a=b'=}")
