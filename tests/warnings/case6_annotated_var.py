# Case 6: an annotated int variable holds a str; warn and behave like python3.
# warning: 3: x is declared int at line 3, but str is assigned here [-Wannotation]
x: int = "bad"
print(x)
