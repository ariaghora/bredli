# str.encode with and without encoding arguments.
s: str = "abc"
print(s.encode())
print(s.encode("utf-8"), s.encode(encoding="ascii"), "é".encode(), "é".encode("latin-1"))
