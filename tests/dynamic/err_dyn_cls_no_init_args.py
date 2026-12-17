# TypeError: Plain() takes no arguments
class Plain:
    def hello(self):
        return "hi"


print(Plain().hello())
print(Plain(5).hello())
