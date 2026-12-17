# Triple-quoted strings: docstrings, newlines and escapes.
"""Module docstring.

Second paragraph.
"""


def f(x: int) -> int:
    """Doc of f."""
    return x + 1


class C:
    '''Class doc'''

    def m(self) -> int:
        '''Method
        doc'''
        return 2


s = """line one
line two\tTab \\ "quoted" ''' """
print(s)
print(len(s))
t = '''a

b'''
print(repr(t))
u = r"""raw \n
 x"""
print(repr(u))
v = """cont \
next"""
print(repr(v))
print(f(1), C().m())
w = "adjacent " """triple""" 'x'
print(w)
"""bare
statement"""
print(repr(""""quote start"""))
