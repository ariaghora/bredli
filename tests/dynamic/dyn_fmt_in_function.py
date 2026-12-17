# a parameter of unknown type used as the format or as the arguments
def fmt(f, a):
    return f % a


print(fmt('%d', 5))
print(fmt('%s-%s', ('a', 'b')))
print(fmt('%(k)s', {'k': 'v'}))
print(fmt(17, 5))
print(fmt(17.5, 5))
print(fmt('%5.1f|', 2.25))
print(fmt('abc', ()))
print(fmt('%s', [1, 2]))
