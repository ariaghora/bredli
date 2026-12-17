# Case 7: a str literal passed to an int parameter; warn and behave like python3.
# warning: 6: parameter 'n' of take is int (line 3), but str is passed here [-Wannotation]
def take(n: int) -> None:
    print(n)

take("a")
