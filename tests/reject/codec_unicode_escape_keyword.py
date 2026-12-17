# expect-error: the codec 'unicode_escape' is not supported by canopy
print(bytes('ab', encoding='unicode_escape'))
