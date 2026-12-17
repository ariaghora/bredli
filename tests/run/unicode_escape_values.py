# \x, \u and \U escapes produce the same strings as the literal characters
print('\x41', '\xe9', '\xff', '\u0041', 'é', '€', '\U00000041', '\U0001F600')
print('\xe9' == 'é', 'é' == 'é', '\U000000e9' == 'é')
print('€' == '€', '\U000020ac' == '€', '\U0001f600' == '😀', '\U0001F600' == '\U0001f600')
print(len('\xe9'), len('€'), len('\U0001F600'), len('\x41\u0042\U00000043'))
print('aéb€c\U0001F600d', len('aéb€c\U0001F600d'))
comb: str = 'é'
acute: str = 'é'
print(comb == acute, len(comb), len(acute))
print('\xe9\n' + 'x', len('\xe9\n'), len('€\t\U0001F600'))
print('\\u00e9', len('\\u00e9'), '\\U0001F600', len('\\x41'))
print(len(' '), len('�'), len('\U0010ffff'), len('ࠀ'), len('߿'))
print('\x41\x42' + 'C', '\101\102', '\0' == '\x00', len('\0€'))
print('é' < '€', '€' < '\U0001F600', '\xe9' > 'e')
