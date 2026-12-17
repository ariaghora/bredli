# len counts code points for 1-, 2-, 3- and 4-byte UTF-8 characters
print(len('a'), len('é'), len('€'), len('😀'))
print(len('日本語'), len('aé€😀'), len('😀😀😀'))
print(len(''), len('é'), len('é'))
print(len('\U0010ffff'), len('ÿ'), len('߿'), len('ࠀ'), len('￿'), len('\U00010000'))
s: str = 'naïve café – 日本 😀'
print(s, len(s))
t: str = '€' + '😀'
print(len(t), t)
print(len('x' + 'é' * 5 + 'y'))
