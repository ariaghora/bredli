# in / not in with non-ASCII strings: matching works on whole characters
s: str = 'naïve café 日本語 😀!'
print('ï' in s, 'é' in s, '日本' in s, '本語' in s, '😀' in s, '日語' in s)
print('é' in 'cafe', 'e' in 'café', 'cafe' in 'café', 'caf' in 'café', 'é' not in 'cafe')
print('é' in 'é', 'é' in 'e', 'e' in 'é', '' in 'é', 'éé' in 'é')
print('😀' in '😀😀', '😀😀😀' in '😀😀', '\U0001f600' in '😀', 'é' in 'café', '\xe9' in 'café')
print('€' in 'a€b', '€' in 'a€b', '€' in 'a$b', 'a€' in 'a€b', '€b' in 'a€b', 'a€b' in 'a€b')
print('日本語' in s, '日本語 😀' in s, '語 😀!' in s, '語  😀' in s)
print('é' in 'e' + 'é', 'ée' in 'é' + 'e' * 3, 'éé' in 'é' * 2)
