# a variable that changes type on alternate iterations of a loop; a loop variable reassigned inside its body
v = 0
for i in range(6):
    if i % 2 == 0:
        v = [i, i]
    else:
        v = len(v) + i
    print(i, v, type(v).__name__)
w = ""
for i in range(4):
    if i == 1:
        w = i
    elif i == 2:
        w = [w]
    else:
        w = str(i)
    print(w)
for k in range(3):
    k = "s" + str(k)
    print(k)
for ch in "ab":
    ch = ord(ch)
    print(ch, type(ch).__name__)
count = 0
while count < 3:
    count = count + 1 if count < 2 else "done"
    print(count)
    if count == "done":
        break
