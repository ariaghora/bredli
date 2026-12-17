# in / not in on two strs: true, false, empty strings, whole string, overlaps
s: str = 'hello world'
print('hello' in s, 'world' in s, 'o w' in s, 'xyz' in s, 'Hello' in s)
print('' in s, '' in '', 'a' in '', s in s, s + '!' in s, s in s + '!')
print('lo wo' not in s, 'low' not in s, '' not in s, 'q' not in '')
print('a' in 'abc')
print('abc' in 'ab', 'abc' in 'abc', 'bc' in 'abc', 'ac' in 'abc')
print('aa' in 'aaa', 'aab' in 'aaab', 'aba' in 'ababab', 'ba' in 'ab' * 3, 'abab' in 'ab' * 2)
print(not 'a' in 'abc', not 'z' in 'abc', not 'z' not in 'abc')
r: bool = 'ab' in 'cabd'
print(r, str('x' in 'xyz'), 'x' in 'xyz' and 'y' in 'xyz', 'x' in 'abc' or 'b' in 'abc')
print(('a' in 'abc') + ('b' in 'abc') + ('z' in 'abc'))
