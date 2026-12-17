# for loops over str by code point; building strings and lists from characters; membership of characters
text = "naïve café 日本 😀!"
count = 0
for ch in text:
    count += 1
print(count, len(text))
out = ""
for ch in text:
    if ch != " ":
        out = ch + out
print(out)
vowels = 0
for ch in text:
    if ch in "aeiouéï":
        vowels += 1
print(vowels)
chars: list[str] = []
for ch in "a😀日":
    chars.append(ch)
    chars.append(ch.upper())
print(chars, len(chars))
for ch in "":
    print("never")
for ch in text[::-1]:
    print(ch, end="")
print()
print("é" in text, "😀" in text, "z" in text, "日本" in text, "" in text, "café 日" in text)
