# string repetition in both orders with 0, 1, negative and large counts
print('ab' * 3)
print(3 * 'ab')
print('ab' * 0 == '')
print(len('ab' * 0))
print(len(0 * 'ab'))
print('ab' * 1)
print(1 * 'ab')
print(len('ab' * -1), len(-1 * 'ab'), len('ab' * -100))
print('[' + 'x' * -5 + ']')
print('-' * 20)
print('=' * 3 + '>' * 2)
print(len('' * 1000), len('abc' * 0), len('abc' * 4))
n: int = 4
s: str = 'xy'
print(s * n, n * s, len(s * n))
print(s * (n - 4) == '')
print('ab' * 2 * 2)
print(2 * 3 * 'z')
print('a' + 'b' * 2 + 'c')
m: int = -2
print('[' + s * m + ']')
