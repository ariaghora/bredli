# ==, !=, <, <=, >, >= on non-ASCII strings compare by code point
e1: str = 'é'
e2: str = '\xe9'
plain: str = 'e'
empty: str = ''
euro: str = '€'
smile: str = '😀'
print(e1 == e2, e1 != e2, e1 == plain, e1 != plain)
print(plain < e1, e1 < euro, euro < smile, e1 < smile, 'z' < e1)
print(e1 > 'z', euro > e1, smile > euro, smile > 'a', 'a' > smile)
bmp_max: str = '￿'
astral: str = '\U00010000'
print(bmp_max < astral, astral > bmp_max, '퟿' < '')
fw: str = '～'
print(fw < smile, smile <= fw, '\U0010ffff' > smile)
print(e1 <= e2, e1 >= e2, e1 < e2, e1 > e2)
ja: str = '日本'
jaa: str = '日本語'
print(ja < jaa, jaa > ja, ja == ja, ja < '日', ja > '日')
print('aé' < 'af', 'aé' > 'af', 'aé' < 'aé€', 'a€' < 'aé', 'a😀' > 'a€')
combined: str = 'é'
print(e1 == combined, e1 > combined, combined < e1)
print(empty < e1, e1 > empty, empty == empty, e1 != empty)
z: str = 'ê'
print(e1 < z, e1 > z, e1 != z, z > e2)
