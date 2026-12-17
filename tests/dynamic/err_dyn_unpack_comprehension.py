# a comprehension raises when the element is bound, before the condition or the element expression run
print("before")
r = [print("elem") for a, b in [(1, 2), (1, 2, 3)]]
print("unreachable", r)
