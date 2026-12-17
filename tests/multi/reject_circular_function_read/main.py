# expect-error: reads the module variable 'A_VALUE', which is not definitely assigned
# python3 runs this and raises AttributeError (the read in get() happens while ca is still running); the error names the variable as the program does.
import ca
