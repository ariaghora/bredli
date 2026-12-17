# a variable that holds an int and then a str: `%` dispatches on the tag at run time
x = 5
x = 'a%d'
print(x % 3)
x = 17
print(x % 5)
x = 'v=%s|%5.1f'
print(x % ('s', 2.25))
x = 7.5
print(x % 2)
x = '%x'
x %= 255
print(x)
y = 9
for i in range(3):
    y = '%03d' % (i + 1) if i % 2 == 0 else i
    print(y)
