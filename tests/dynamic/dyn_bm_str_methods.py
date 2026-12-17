# str methods called through a Value receiver (every name is also a method of a class of the program, so the checker lets it through)
class K:
    def count(self) -> int:
        return 0

    def endswith(self) -> int:
        return 0

    def expandtabs(self) -> int:
        return 0

    def find(self) -> int:
        return 0

    def index(self) -> int:
        return 0

    def isascii(self) -> int:
        return 0

    def isspace(self) -> int:
        return 0

    def join(self) -> int:
        return 0

    def ljust(self) -> int:
        return 0

    def lstrip(self) -> int:
        return 0

    def partition(self) -> int:
        return 0

    def removeprefix(self) -> int:
        return 0

    def removesuffix(self) -> int:
        return 0

    def replace(self) -> int:
        return 0

    def rfind(self) -> int:
        return 0

    def rindex(self) -> int:
        return 0

    def rjust(self) -> int:
        return 0

    def rpartition(self) -> int:
        return 0

    def rsplit(self) -> int:
        return 0

    def rstrip(self) -> int:
        return 0

    def split(self) -> int:
        return 0

    def splitlines(self) -> int:
        return 0

    def startswith(self) -> int:
        return 0

    def strip(self) -> int:
        return 0

    def zfill(self) -> int:
        return 0

    def center(self) -> int:
        return 0


R = ['  Hello, World  ', 'abcabcabc', 'héllo wörld ünï', '', 'a\tb\n', 'aaaa', '+12', '-5', 'a,b,,c,', ' \t\n ', '€€-€', '　a b c　',
     'line1\nline2\r\nline3\rline4\x0bx\x0cy\x1cz\x85w\u2028v\u2029']
for s in R:
    print(repr(s))
    print(s.count('a'), s.count(''), s.count('aa'), s.count('a', 1), s.count('a', 1, 3), s.count('', 5), s.count('', 2, -1), s.count('c', -3), s.count('é'), s.count('€', 1))
    print(s.find('l'), s.find('l', 3), s.find(''), s.find('', 99), s.find('b', -5, -1), s.find('ö'), s.rfind('a'), s.rfind(''), s.rfind('a', 0, 3), s.rfind('€'), s.find('a', None, 2))
    print(s.startswith('a'), s.startswith(''), s.startswith('ab', 0), s.startswith(('x', 'ab')), s.startswith('b', 1), s.startswith('c', 1, 2), s.startswith('', 3), s.startswith('', 100))
    print(s.endswith('c'), s.endswith('bc', 0, 5), s.endswith(('x', '€')), s.endswith('', 1, 2), s.endswith('a', -1), s.endswith('x', None, None))
    print(s.replace('a', 'X'), s.replace('', '-'), s.replace('', '-', 2), s.replace('a', ''), s.replace('aa', 'b'), s.replace('a', 'b', 0), s.replace('a', 'bb', 2), s.replace('é', 'e'), s.replace('€', 'EUR', -1))
    print(s.split(), s.split(None), s.split(None, 1), s.split(None, 0), s.split(','), s.split(',', 1), s.split('a'), s.split('abc', 1), s.split('€'))
    print(s.rsplit(), s.rsplit(None, 1), s.rsplit(','), s.rsplit(',', 2), s.rsplit('a', 1), s.split('a', -1), s.rsplit(None, -1), s.rsplit(None, 0))
    print(s.strip(), s.lstrip(), s.rstrip(), s.strip('a'), s.lstrip('ab'), s.rstrip('c,'), s.strip(None), s.strip(''), s.strip(' H'), s.strip('€'), s.strip('-+1'))
    print(s.partition('b'), s.partition('zz'), s.rpartition('b'), s.rpartition('zz'), s.partition('€'), s.rpartition('a'), s.rpartition(','), s.partition('abc'))
    print(s.removeprefix('a'), s.removeprefix(''), s.removeprefix('abc'), s.removesuffix('c'), s.removesuffix(''), s.removesuffix('€'), s.removesuffix('bcabc'))
    print(s.zfill(5), s.zfill(0), s.zfill(-3), s.zfill(12), s.center(11), s.center(10, '*'), s.center(5, '€'), s.center(4), s.center(3, '-'), s.center(7, 'x'), s.center(6, 'x'))
    print(s.ljust(9), s.ljust(9, '.'), s.rjust(9), s.rjust(2), s.rjust(12, '€'), s.ljust(-1))
    print(s.splitlines(), s.splitlines(True), s.splitlines(False), s.splitlines(1), s.splitlines(0))
    print(s.expandtabs(), s.expandtabs(4), s.expandtabs(0), s.expandtabs(-2), s.expandtabs(1), s.isspace(), s.isascii())
    print(s.upper(), s.lower())
for sp in [',', '', 'ab', '-']:
    print(sp.join(R), sp.join('xyz'), sp.join([]), sp.join((R[0],)), sp.join({'k': 1, 'j': 2}), sp.join(R[:2]))
