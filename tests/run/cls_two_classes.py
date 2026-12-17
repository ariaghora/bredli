# two classes that refer to each other's instances
class Book:
    def __init__(self, title: str, pages: int) -> None:
        self.title = title
        self.pages = pages
        self.reader = ""

    def is_free(self) -> bool:
        return self.reader == ""


class Reader:
    def __init__(self, name: str) -> None:
        self.name = name
        self.read = 0

    def finish(self, b: Book) -> None:
        self.read += b.pages
        b.reader = self.name


b1 = Book("Dune", 600)
b2 = Book("Emma", 400)
r = Reader("zoe")
print(b1.is_free(), b2.is_free())
r.finish(b1)
print(b1.is_free(), b1.reader, r.read)
r.finish(b2)
print(r.read, b2.reader)
