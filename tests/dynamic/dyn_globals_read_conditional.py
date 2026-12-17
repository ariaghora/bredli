# names bound in a branch or a loop are readable through globals() exactly once they are bound
ks = ['x', 'y']
for i in range(2):
    if i == 1:
        y = 5
    print(i)
print(globals()[ks[1]])
x = 2
print(globals()[ks[0]])
for x in [7, 8]:
    pass
print(globals()[ks[0]])
