def make():
    class C:
        a = 1

        def m(self):
            return 2

    return C


C = make()
o = C()
o.x = 5
o.__dict__['y'] = 6
print(o.y, o.__dict__)
