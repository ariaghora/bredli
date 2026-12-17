# expect-error: the error handler 'namereplace' is not supported by canopy
print('aé'.encode('ascii', errors='namereplace'))
