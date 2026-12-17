# a linked list: a field that is None or an instance, walked with a loop
class Node:
    def __init__(self, value, nxt):
        self.value = value
        self.next = nxt


class LinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def push(self, value):
        self.head = Node(value, self.head)
        self.size += 1

    def to_list(self):
        out = []
        cur = self.head
        for i in range(self.size):
            out.append(cur.value)
            cur = cur.next
        return out


lst = LinkedList()
print(lst.to_list(), lst.size)
for i in range(5):
    lst.push(i * i)
print(lst.to_list(), lst.size)
lst.push("top")
print(lst.to_list())
print(lst.head.value, lst.head.next.value)
