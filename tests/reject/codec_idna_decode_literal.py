# expect-error: the codec 'IDNA' is not supported by canopy
print(b'xn--a-bga'.decode('IDNA'))
