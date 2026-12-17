# a value of unknown type: numbers keep their modulo, a str formats
vals = [7, 7.5, True, '%d', -7]
print(vals[0] % 3, vals[1] % 2, vals[2] % 2, vals[4] % 3)
print(vals[0] % 3.0, vals[4] % -3, vals[1] % -2)
print(vals[3] % 3, vals[3] % vals[0], vals[3] % vals[2])
print(vals[3] % (vals[0],), (vals[0] % vals[2:3][0]))
acc = vals[0]
acc %= 4
print(acc)
acc = vals[3]
acc %= 9
print(acc)
acc %= 1 if False else ()
print(acc)
