# in / not in as conditions of if, while, conditional expressions, assert, and/or/not
def classify(word: str) -> str:
    if 'a' in word and 'e' not in word:
        return 'a, no e'
    elif 'e' in word or 'i' in word:
        return 'e or i'
    elif not 'y' in word:
        return 'no y'
    return 'other'


print(classify('banana'), classify('bean'), classify('sky'), classify('ice'), classify('xyz'))

count: int = 0
buf: str = ''
while 'xxxx' not in buf:
    buf += 'x'
    count += 1
print(count, buf)

t: str = 'abcabcabc'
n: int = 0
while 'cc' not in t and n < 5:
    n += 1
    t += 'c'
print(n, t)

m: int = 0
while 'z' not in 'abc':
    m += 1
    if m == 3 or 'b' in 'abc' and m > 1:
        break
print(m)

pick: str = 'yes' if 'k' in 'kite' else 'no'
pick2: str = 'yes' if 'k' in 'bite' else 'no'
print(pick, pick2)
assert 'a' in 'abc'
assert 'z' not in 'abc', 'z is not in abc'
for i in range(10):
    if str(i) in '1357':
        print(i, 'is an odd digit below 8')
    elif str(i) not in '02468':
        print(i, 'is 9')
