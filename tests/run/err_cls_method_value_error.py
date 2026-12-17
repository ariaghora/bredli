# an error in a nested method call stops the program; stdout before it is kept
class Stack:
    def __init__(self) -> None:
        self.items = [1]

    def top(self) -> int:
        return self.items[-1]

    def drop(self) -> None:
        del self.items[-1]


s = Stack()
print(s.top())
s.drop()
print(len(s.items))
print(s.top())
