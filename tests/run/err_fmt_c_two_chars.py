# TypeError: format argument: %c requires an integer or a unicode character, not a string of length 2
c: str = "%c"
print(c % "a")
print(c % "ab")
print("unreachable")
