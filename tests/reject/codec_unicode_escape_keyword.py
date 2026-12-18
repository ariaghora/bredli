# expect-error: the codec 'punycode' is not supported by canopy
print(bytes('ab', encoding='punycode'))
