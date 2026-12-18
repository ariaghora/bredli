class Message:
    def __init__(self, label):
        self.label = label

    from helper import walk, VALUE as TAG
    import helper as h

m = Message("hello")
print(m.walk(), Message.TAG, Message.h.VALUE)
