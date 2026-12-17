# a binary search tree with recursive insert and in-order traversal
class Tree:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None

    def insert(self, key):
        if key < self.key:
            if self.left is None:
                self.left = Tree(key)
            else:
                self.left.insert(key)
        else:
            if self.right is None:
                self.right = Tree(key)
            else:
                self.right.insert(key)

    def walk(self, out):
        if self.left is not None:
            self.left.walk(out)
        out.append(self.key)
        if self.right is not None:
            self.right.walk(out)

    def height(self):
        hl = 0
        hr = 0
        if self.left is not None:
            hl = self.left.height()
        if self.right is not None:
            hr = self.right.height()
        return 1 + max(hl, hr)


root = Tree(50)
for k in [30, 70, 20, 40, 60, 80, 35, 45, 65]:
    root.insert(k)
out = []
root.walk(out)
print(out)
print(root.height())
words = Tree("m")
for w in ["c", "x", "a", "q"]:
    words.insert(w)
out2 = []
words.walk(out2)
print(out2, words.height())
