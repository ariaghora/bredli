# Output produced inside a loop, then a ZeroDivisionError mid-loop, exit 1
def run(limit: int) -> None:
    for i in range(limit):
        print('step', i, 10 // (3 - i))
    print('never printed')


print('begin')
run(6)
