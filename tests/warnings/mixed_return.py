# -Wmixed: an untyped function whose return type holds int and str.
# flag: -Wmixed
# warning: 7: return value of 'choose' holds int and str, so it is stored as a tagged value and access is slower [-Wmixed]
def choose(flag: bool):
    if flag:
        return 1
    return "two"
print(choose(True), choose(False))
