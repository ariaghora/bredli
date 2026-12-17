# in / not in evaluates the needle first, then the haystack, exactly once each
def show(s: str) -> str:
    print('eval', s)
    return s


print(show('b') in show('abc'))
print(show('z') not in show('abc'))
print(show('q') in show('abc') and show('a') in show('abc'))
print(show('a') in show('abc') or show('z') in show('abc'))
print(show('') in show(''))
