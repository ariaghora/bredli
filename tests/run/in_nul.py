# in / not in with strings that contain NUL characters
print('\0' in 'a\0b', 'b' in 'a\0b', '\0b' in 'a\0b', 'a\0c' in 'a\0b', '\0' not in 'ab', '' in '\0')
print('\0\0' in 'a\0b', 'a\0b' in 'a\0b', 'b\0' in 'a\0b', '\0' in '\0')
