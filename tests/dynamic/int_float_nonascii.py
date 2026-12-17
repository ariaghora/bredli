# int() and float() of a str with non-ASCII digits or white space (they come through the class values int and float)
fs = [int, float]
for text in ["٣", "٣٤", " ٣ ", "１２３", "٣ ", " ٣", "1٣", "+٣", "-٣", "٣_٤", "x٣", "٣x", "\x1c٣", "　٣　", "٣٤.٥", "١e٢", "٣​", "٣ ٤", "𝟏𝟐", "²", "½", "٣٠"]:
    for f in fs:
        try:
            print(repr(text), f.__name__, f(text))
        except ValueError as e:
            print(repr(text), f.__name__, "ValueError:", e)
