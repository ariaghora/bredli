# a long string repeated 1000 times, its length and comparisons
base: str = 'The quick brown fox jumps over the lazy dog. 0123456789 -_-'
big: str = base * 1000
print(len(base))
print(len(big))
print(len(big + big))
print(big == base * 1000, big != base * 1000)
print(big < big + 'a', big > base * 999)
print(big == base * 999 + base)
print(len(1000 * base) == len(big))
bigger: str = big * 10
print(len(bigger))
words: str = ''
for i in range(1000):
    words += 'ab'
print(len(words), words == 'ab' * 1000)
print(len('x' * 100000))
print(len(('xy' * 500) * 20))
