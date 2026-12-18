# Lone surrogate escapes (\ud800..\udfff and \U0000d800..\U0000dfff) in string literals.
s1 = '\ud800'
s2 = 'a\U0000dfffb'
s3 = '\ud800\udc00'
s4 = f'x\ud83dy'

print(len(s1), ord(s1), repr(s1), s1 == chr(0xd800))
print(len(s2), [ord(c) for c in s2], repr(s2), s2[1] == chr(0xdfff), s2[1:2] == '\udfff')
print(len(s3), [ord(c) for c in s3], repr(s3))
print(len(s4), ord(s4[1]), repr(s4))

# Ordering around the surrogate range
print('\ud7ff' < '\ud800' < '\udbff' < '\udc00' < '\udfff' < '\ue000')
print('\ud800' == '\U0000d800', '\ud800' != '\ud801')

# surrogatepass encoding vs strict utf-8 encoding
print(s1.encode('utf-8', 'surrogatepass'))
print(s2.encode('utf-8', 'surrogatepass'))
print(s3.encode('utf-8', 'surrogatepass'))
print(s1.encode('utf-8', 'surrogatepass').decode('utf-8', 'surrogatepass') == s1)

for sample in (s1, s2, s3):
    try:
        sample.encode('utf-8')
        print('UNEXPECTED')
    except UnicodeEncodeError as e:
        print('UnicodeEncodeError', type(e).__name__)
