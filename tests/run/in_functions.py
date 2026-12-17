# in / not in through function parameters and returns
def has(hay: str, needle: str) -> bool:
    return needle in hay


def lacks(hay: str, needle: str) -> bool:
    return needle not in hay


def count_in(hay: str, a: str, b: str, c: str) -> int:
    n: int = 0
    if a in hay:
        n += 1
    if b in hay:
        n += 1
    if c in hay:
        n += 1
    return n


print(has('banana', 'nan'), has('banana', 'nab'), has('banana', 'ana'), has('banana', 'bananas'))
print(lacks('banana', 'nan'), lacks('banana', 'x'), has('', ''), has('', 'a'), lacks('', ''))
print(count_in('banana', 'b', 'n', 'z'), count_in('', '', '', ''), count_in('abc', 'abc', 'abcd', 'c'))
word: str = 'level'
print(has(word * 2, 'll'), has(word + word, 'ell'), has(word, word + 'x'))
