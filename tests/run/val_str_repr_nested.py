# item 6 (tagged runtime value): str repr nested
data = {
    'name': "o'neil",
    'tags': ['a', "b'c", 'd"e', 'café'],
    'pos': (1, -2.5),
    'none': None,
    'flag': True,
    'nested': {'k': [1, {'z': ()}]},
}
print(data)
print(repr(data['tags']))
print(str(data['pos']), str(data['none']))
for k in data:
    print(k + ':', data[k])
