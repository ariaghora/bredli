# item 7 (run-time changes of classes and names): delete one instance
class Node:
    def __init__(self, label: str) -> None:
        self.label = label
        self.size = len(label)


nodes = [Node('a'), Node('bb'), Node('ccc')]
del nodes[1].size
for n in nodes:
    print(n.label, hasattr(n, 'size'))
for n in nodes:
    if hasattr(n, 'size'):
        print(n.size)
    else:
        print('no size for', n.label)
