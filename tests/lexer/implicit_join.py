# implicit line joining inside (), [], {}
x = (1 +
     2 +
  3)
y = [1,
# a comment inside brackets

     2, 3]
z = {1: 2,
     3: 4}


def f(a: int,
      b: int) -> int:
    return (a
            + b)


w = ( # open paren then comment
)
v = f(
    1,
    2,
)
nested = [(1,
   2), {3:
   4}]
