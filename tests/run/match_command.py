# match statement on a split command line: sequence and capture patterns.
def cmd(line: str) -> str:
    match line.split():
        case ["go", direction]:
            return "going " + direction
        case ["pick", "up", item]:
            return "picking " + item
        case ["quit"] | ["exit"]:
            return "bye"
        case ["say", *words] if len(words) > 0:
            return "saying " + " ".join(words)
        case []:
            return "nothing"
        case _:
            return "unknown"


for c in ["go north", "pick up key", "quit", "exit", "say hi there", "say", "", "dance now"]:
    print(cmd(c))


x = (1, (2, 3))
match x:
    case (k1, (k2, k3)):
        print(k1, k2, k3)
match 5, 6:
    case p, q:
        print(p + q)
match x:
    case [1, [2, z]] as whole:
        print(z, whole)
for i in range(5):
    match i:
        case 1:
            continue
        case 3:
            break
        case _:
            print("i", i)
match [1, 2]:
    case [a, b] if a > b:
        print("gt")
    case [a, b]:
        print("le", a, b)
match 1:
    case 2:
        print("no")
print("done")
