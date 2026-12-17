# pass statements and functions that return nothing
def nothing() -> None:
    pass


def also_nothing(n: int) -> None:
    if n > 0:
        pass
    else:
        print('non-positive', n)


def loop_pass() -> None:
    for i in range(3):
        pass
    print('i after loop', i)


nothing()
also_nothing(1)
also_nothing(-1)
loop_pass()
if True:
    pass
while False:
    pass
for k in range(0):
    pass
x: int = 3
if x > 5:
    pass
elif x > 2:
    print('elif branch')
else:
    pass
print('end')
