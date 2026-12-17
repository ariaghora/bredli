class S(str):
    def shout(self):
        return self.upper() + '!'


s = S('abc')
print(s, s.shout(), len(s), s[0], s + 'd', s == 'abc', 'b' in s, repr(s), type(s).__name__, isinstance(s, str), hash(s) == hash('abc'))
print(s.split('b'), s.replace('a', 'x'), ' '.join([s, s]), '%s-%s' % (s, 1), f'{s}|{s!r}', s * 2, sorted(S('cab')))


class N(int):
    def double(self):
        return self * 2


n = N(21)
print(list(range(N(3))), [10, 20, 30][N(1)], '%d' % n, f'{n:05d}', bool(N(0)), bool(n))


class F(float):
    pass


f = F(1.5)
print(f, f + 1, f * 2, f == 1.5, repr(f), type(f).__name__, isinstance(f, float), round(f))
