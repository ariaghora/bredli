# fizzbuzz for 1..45 with a helper, and a count of each kind
def fizzbuzz(n: int) -> str:
    if n % 15 == 0:
        return 'FizzBuzz'
    if n % 3 == 0:
        return 'Fizz'
    if n % 5 == 0:
        return 'Buzz'
    return str(n)


fizz: int = 0
buzz: int = 0
both: int = 0
plain: int = 0
for n in range(1, 46):
    out: str = fizzbuzz(n)
    print(out)
    if out == 'FizzBuzz':
        both += 1
    elif out == 'Fizz':
        fizz += 1
    elif out == 'Buzz':
        buzz += 1
    else:
        plain += 1
print('fizz', fizz, 'buzz', buzz, 'both', both, 'plain', plain)
line: str = ''
for n in range(1, 16):
    line += fizzbuzz(n) + ' '
print(line)
for n in range(1, 16):
    print(fizzbuzz(n), end=' ' if n < 15 else '\n')
